import asyncio
import socketio
import math
from uvicorn import Server, Config

sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')
app = socketio.ASGIApp(sio)

# --- Game Constants ---
SPEED = 5
BULLET_SPEED = 10
MAX_HEALTH = 5
PLAYER_SIZE = 30

# State storage
rooms = {"default": {"players": {}, "bullets": []}}

@sio.event
async def connect(sid, environ):
    # Initialize player with health and movement keys
    rooms["default"]["players"][sid] = {
        "x": 250, 
        "y": 250,
        "health": MAX_HEALTH,
        "keys": {"w": False, "s": False, "a": False, "d": False}
    }
    print(f"Player {sid} joined the fray.")

@sio.event
async def key_update(sid, data):
    if sid in rooms["default"]["players"]:
        rooms["default"]["players"][sid]["keys"] = data["keys"]

@sio.event
async def shoot(sid, data):
    player = rooms["default"]["players"].get(sid)
    if player:
        # Calculate vector from player center to mouse position
        center_x = player["x"] + (PLAYER_SIZE / 2)
        center_y = player["y"] + (PLAYER_SIZE / 2)
        
        dx = data["mx"] - center_x
        dy = data["my"] - center_y
        angle = math.atan2(dy, dx)
        
        # Spawn bullet at player center
        rooms["default"]["bullets"].append({
            "owner": sid,
            "x": center_x,
            "y": center_y,
            "vx": math.cos(angle) * BULLET_SPEED,
            "vy": math.sin(angle) * BULLET_SPEED
        })

@sio.event
async def disconnect(sid):
    if sid in rooms["default"]["players"]:
        del rooms["default"]["players"][sid]
        print(f"Player {sid} left.")

async def game_loop():
    while True:
        room = rooms["default"]
        players = room["players"]
        bullets = room["bullets"]

        # 1. Update Player Positions
        for sid, data in list(players.items()):
            k = data["keys"]
            if k.get("w"): data["y"] -= SPEED
            if k.get("s"): data["y"] += SPEED
            if k.get("a"): data["x"] -= SPEED
            if k.get("d"): data["x"] += SPEED

        # 2. Update Bullets and Check Collisions
        for b in bullets[:]:
            b["x"] += b["vx"]
            b["y"] += b["vy"]
            
            # Remove bullets that go off-screen (600x600)
            if not (0 <= b["x"] <= 600 and 0 <= b["y"] <= 600):
                if b in bullets: bullets.remove(b)
                continue

            # Check collision with every player EXCEPT the shooter
            for target_sid, p_data in list(players.items()):
                if target_sid != b["owner"]:
                    # AABB Collision logic
                    if (p_data["x"] < b["x"] < p_data["x"] + PLAYER_SIZE and 
                        p_data["y"] < b["y"] < p_data["y"] + PLAYER_SIZE):
                        
                        # Apply damage
                        p_data["health"] -= 1
                        if b in bullets: bullets.remove(b)
                        
                        # Check for death
                        if p_data["health"] <= 0:
                            print(f"Player {target_sid} was destroyed!")
                            del players[target_sid]
                        break
        
        # 3. Broadcast unified state
        await sio.emit('state_update', {"players": players, "bullets": bullets})
        
        # Maintain ~60Hz
        await asyncio.sleep(0.015)

if __name__ == "__main__":
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    config = Config(app=app, host="127.0.0.1", port=5000, loop=loop)
    server = Server(config)
    
    loop.create_task(game_loop())
    loop.run_until_complete(server.serve())