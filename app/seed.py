from .extensions import db
from .models import Car

SEED_CARS = [
('Maruti Baleno','Maruti Suzuki','Indian',1499,5,'Petrol','Manual','https://images.unsplash.com/photo-1552519507-da3b142c6e3d?auto=format&fit=crop&w=1000&q=85','City favourite'),
('Hyundai Creta','Hyundai','Indian',2299,5,'Petrol','Automatic','https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?auto=format&fit=crop&w=1000&q=85','Comfort'),
('Tata Nexon','Tata','Indian',1899,5,'Petrol','Manual','https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?auto=format&fit=crop&w=1000&q=85','Adventure'),
('Mahindra Thar','Mahindra','Indian',2999,4,'Diesel','Manual','https://images.unsplash.com/photo-1519245659620-e859806a8d3b?auto=format&fit=crop&w=1000&q=85','Weekend ready'),
('BMW 3 Series','BMW','Luxury',7999,5,'Petrol','Automatic','https://images.unsplash.com/photo-1555215695-3004980ad54e?auto=format&fit=crop&w=1000&q=85','Executive'),
('Mercedes C-Class','Mercedes-Benz','Luxury',8999,5,'Petrol','Automatic','https://images.unsplash.com/photo-1618843479313-40f8afb4b4d8?auto=format&fit=crop&w=1000&q=85','Premium'),
('Audi A6','Audi','Luxury',9999,5,'Petrol','Automatic','https://images.unsplash.com/photo-1606664515524-ed2f786a0bd6?auto=format&fit=crop&w=1000&q=85','Luxury'),
('Porsche 911','Porsche','Luxury',18999,2,'Petrol','Automatic','https://images.unsplash.com/photo-1503376780353-7e6692767b70?auto=format&fit=crop&w=1000&q=85','Sports'),
]
def seed_cars():
    if Car.query.count(): return
    for name,brand,cat,price,seats,fuel,trans,img,tag in SEED_CARS:
        db.session.add(Car(name=name,brand=brand,category=cat,price_per_day=price,seats=seats,fuel=fuel,transmission=trans,image_url=img,description=tag))
    db.session.commit()
