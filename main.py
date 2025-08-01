import json
with open('menu.json','r') as f:
    menu = json.load(f)
print("Welcome to AI pizza delivery services!")
print("Menu: ")
print("Pizzas:", menu["pizzas"])
print("Toppings:", menu["toppings"])
print("Extras:", menu["extras"]) 