from openpyxl import Workbook

file_path = 'D:/sherkat/example.xlsx'
workbook = Workbook()
sheet = workbook.active
cell = sheet.cell(row=3, column=5)
cell.value = 'Hello, World!'
workbook.save(filename=file_path)

from openpyxl import load_workbook

file_path = 'D:/sherkat/example.xlsx'
workbook = load_workbook(filename=file_path)
sheet = workbook.active
cell = sheet.cell(row=4, column=5)
cell.value = 'Hello, World!'
workbook.save(filename=file_path)

#code aval zamAni khoobe ke file excel hanooz vojood nadAre
#code dovom faghat vaghti ye file be oon esm tooye folder bAshe kAr mikone va edditesh mikone


# Define the items and their respective quantities and prices
items = [
    {'name': 'خاک چاپی', 'price': 15000},
    {'name': 'خاک سانسوریا متوسط', 'price': 15000},
    {'name': 'خاک کاکتوس', 'price': 15000},
    {'name': 'خاک شمعدانی', 'price': 15000},
    {'name': 'خاک بنسای', 'price': 15000},
    {'name': 'خاک فله ای پنج کیلویی', 'price': 25000},
    {'name': 'خاک فله ای ده کیلویی', 'price': 50000},
    {'name': 'خاک آزالیا', 'price': 15000},

]

# Prompt the user to enter the quantity for each item
for item in items:
    quantity = int(input(f"Enter the quantity for {item['name']}: "))
    item['quantity'] = quantity

# Calculate the total cost and generate the bill
bill = ''
total_cost = 0
bill += '-----------------------\n'
bill += '         فاکتور خرید\n'
bill += '-----------------------\n'
for item in items:
    quantity = item['quantity']
    price = item['price']
    item_cost = quantity * price
    total_cost += item_cost
    if quantity != 0:
    
        bill += f"{item['name']}{price} - {quantity} عدد: {item_cost} تومان\n"

x = input("Hamlo naghl bAshe yA na: ")
if x == "1" :
    y = int(total_cost/10)
    bill += f'حمل و نقل: {total_cost/10} تومان\n'
elif x == "0" :
    bill += f""
    y = 0
bill += '-----------------------\n'
bill += f'مجموع قابل پرداخت: {total_cost + y} تومان\n'
bill += '-----------------------\n'

# Print the bill
print(bill)
