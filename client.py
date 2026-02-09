import asyncio
import pygame
import socketio

sio = socketio.AsyncClient()
players_data = {}
bullets_data = []

@sio.event
def connect():
    print("Connected to server! My ID:", sio.sid)

@sio.event
def state_update(data):
    global players_data, bullets_data
    # Handling the new dictionary structure from the server
    players_data = data.get("players", {})
    bullets_data = data.get("bullets", [])

async def main():
    pygame.init()
    screen = pygame.display.set_mode((600, 600))
    pygame.display.set_caption("WSAD Shooting Game")
    clock = pygame.time.Clock()

    try:
        await sio.connect('http://127.0.0.1:5000')
    except:
        print("Could not connect to server!")
        return

    running = True
    while running:
        # 1. Handle Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            # SHOOTING: Emit mouse position on click
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                await sio.emit('shoot', {"mx": mx, "my": my})

        # 2. Local Input (Movement)
        keys = pygame.key.get_pressed()
        key_state = {
            "w": bool(keys[pygame.K_w]),
            "s": bool(keys[pygame.K_s]),
            "a": bool(keys[pygame.K_a]),
            "d": bool(keys[pygame.K_d])
        }
        await sio.emit('key_update', {"keys": key_state})

        # 3. Render
        screen.fill((30, 30, 30))
        
        # Draw Bullets
        for b in bullets_data:
            pygame.draw.circle(screen, (255, 255, 0), (int(b["x"]), int(b["y"])), 4)

        # Draw Players
        for sid, data in players_data.items():
            # Identify self vs enemies
            color = (0, 255, 0) if sid == sio.sid else (255, 0, 0)
            
            # Draw player square
            rect = (data["x"], data["y"], 30, 30)
            pygame.draw.rect(screen, color, rect)
            
            # Draw Health Bar (Small white pips above the player)
            for i in range(data.get("health", 0)):
                pygame.draw.rect(screen, (255, 255, 255), (data["x"] + (i * 6), data["y"] - 10, 4, 4))

        pygame.display.flip()
        
        # 4. Networking/Background tasks
        await asyncio.sleep(0) 
        clock.tick(60)

    await sio.disconnect()
    pygame.quit()

if __name__ == '__main__':
    asyncio.run(main())