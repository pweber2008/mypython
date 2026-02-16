import requests

from dataclasses import dataclass

@dataclass
class Person:
    id: int
    name: str
    company: str
    username: str
    email: str
    address: str
    zip: str
    state: str
    country: str
    phone: str
    photo: str

    @staticmethod
    def from_dict(data: dict) -> "Person":
        return Person(
            id=data["id"],
            name=data["name"],
            company=data["company"],
            username=data["username"],
            email=data["email"],
            address=data["address"],
            zip=data["zip"],
            state=data["state"],
            country=data["country"],
            phone=data["phone"],
            photo=data["photo"],
        )


def load_data(url):
    response = requests.get(url)
    response.raise_for_status()
    data = response.json()
    persons = []
    for person_data in data:
        persons.append(Person.from_dict(person_data))
    return persons

if __name__ == "__main__":
    try:
        url = "https://fake-json-api.mock.beeceptor.com/users"
        persons = load_data(url)
        for person in persons:
            print(person.name)
    except:
        print("Došlo k chybě při čtení.") 