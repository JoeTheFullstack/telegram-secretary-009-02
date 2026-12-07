'''
# Define the items and their respective quantities and prices
items = [
    {'name': 'خاک چاپی', 'price': 15000},
    {'name': 'خاک سانسوریا متوسط', 'price': 15000},
    {'name': 'خاک کاکتوس', 'price': 12000},
    {'name': 'خاک شمعدانی', 'price': 15000},
    {'name': 'خاک بنسای', 'price': 15000},
    {'name': 'خاک فله ای پنج کیلویی', 'price': 25000},
    {'name': 'خاک فله ای ده کیلویی', 'price': 50000},
    {'name': 'خاک آزالیا', 'price': 15000},
    {'name': 'حمل و نقل', 'price': 267000}
]

# Prompt the user to enter the quantity for each item
for item in items:
    quantity = int(input(f"Enter the quantity for {item['name']}: "))
    item['quantity'] = quantity

# Calculate the total cost
total_cost = 0
for item in items:
    quantity = item['quantity']
    price = item['price']
    item_cost = quantity * price
    total_cost += item_cost

# Print the total cost
print('مبلغ قابل پرداخت:', total_cost)

'''
'''
# Define the items and their respective quantities and prices
items = [
    {'name': 'خاک چاپی', 'price': 15000},
    {'name': 'خاک سانسوریا متوسط', 'price': 15000},
    {'name': 'خاک کاکتوس', 'price': 12000},
    {'name': 'خاک شمعدانی', 'price': 15000},
    {'name': 'خاک بنسای', 'price': 15000},
    {'name': 'خاک فله ای پنج کیلویی', 'price': 25000},
    {'name': 'خاک فله ای ده کیلویی', 'price': 50000},
    {'name': 'خاک آزالیا', 'price': 15000},
    {'name': 'حمل و نقل', 'price': 267000}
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
    bill += f"{item['name']} - {quantity} عدد: {item_cost} تومان\n"

bill += '-----------------------\n'
bill += f'مجموع قابل پرداخت: {total_cost} تومان\n'
bill += '-----------------------\n'

# Print the bill
print(bill)

'''
'''
# Define the items and their respective quantities and prices
items = [
    {'name': 'خاک چاپی', 'price': 15000},
    {'name': 'خاک سانسوریا متوسط', 'price': 15000},
    {'name': 'خاک کاکتوس', 'price': 12000},
    {'name': 'خاک شمعدانی', 'price': 15000},
    {'name': 'خاک بنسای', 'price': 15000},
    {'name': 'خاک فله ای پنج کیلویی', 'price': 25000},
    {'name': 'خاک فله ای ده کیلویی', 'price': 50000},
    {'name': 'خاک آزالیا', 'price': 15000},
    {'name': 'حمل و نقل', 'price': 267000}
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
    bill += f"{item['name']}{price} - {quantity} عدد: {item_cost} تومان\n"

bill += '-----------------------\n'
bill += f'مجموع قابل پرداخت: {total_cost} تومان\n'
bill += '-----------------------\n'

# Print the bill
print(bill)
'''
'''
from tabulate import tabulate
from PIL import Image, ImageDraw, ImageFont

# Define the items and their respective quantities and prices
items = [
    {'name': 'خاک چاپی', 'price': 15000},
    {'name': 'خاک سانسوریا متوسط', 'price': 15000},
    {'name': 'خاک کاکتوس', 'price': 12000},
    {'name': 'خاک شمعدانی', 'price': 15000},
    {'name': 'خاک بنسای', 'price': 15000},
    {'name': 'خاک فله ای پنج کیلویی', 'price': 25000},
    {'name': 'خاک فله ای ده کیلویی', 'price': 50000},
    {'name': 'خاک آزالیا', 'price': 15000},
    {'name': 'حمل و نقل', 'price': 267000}
]

# Prompt the user to enter the quantity for each item
for item in items:
    quantity = int(input(f"Enter the quantity for {item['name']}: "))
    item['quantity'] = quantity

# Create a table from the items list
table = []
for item in items:
    name = item['name']
    quantity = item['quantity']
    price = item['price']
    item_cost = quantity * price
    table.append([name, quantity, price, item_cost])

# Calculate the total cost
total_cost = sum(item['quantity'] * item['price'] for item in items)

# Add a row for the total cost
table.append(['', '', 'مجموع قابل پرداخت:', total_cost])

# Generate the table output
table_output = tabulate(table, headers=['نام محصول', 'تعداد', 'قیمت واحد', 'قیمت کل'], tablefmt='pretty', showindex=False)

# Create an image with the table text
image = Image.new('RGB', (800, 600), color=(255, 255, 255))
draw = ImageDraw.Draw(image)
font = ImageFont.truetype("Arial.ttf", 16)
draw.text((10, 10), table_output, font=font, fill=(0, 0, 0))

# Save the image as PNG or JPG
image.save('bill.png')  # Change the file extension to '.jpg' for JPG format

print('The bill has been saved as an image.')
'''
'''
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


from tabulate import tabulate
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

# Define the items and their respective quantities and prices
items = [
    {'name': 'خاک چاپی', 'price': 15000},
    {'name': 'خاک سانسوریا متوسط', 'price': 15000},
    {'name': 'خاک کاکتوس', 'price': 12000},
    {'name': 'خاک شمعدانی', 'price': 15000},
    {'name': 'خاک بنسای', 'price': 15000},
    {'name': 'خاک فله ای پنج کیلویی', 'price': 25000},
    {'name': 'خاک فله ای ده کیلویی', 'price': 50000},
    {'name': 'خاک آزالیا', 'price': 15000},
    {'name': 'حمل و نقل', 'price': 267000}
]

# Prompt the user to enter the quantity for each item
for item in items:
    quantity = int(input(f"Enter the quantity for {item['name']}: "))
    item['quantity'] = quantity

# Create a table from the items list
table = []
for item in items:
    name = item['name']
    quantity = item['quantity']
    price = item['price']
    item_cost = quantity * price
    table.append([name, quantity, price, item_cost])

# Calculate the total cost
total_cost = sum(item['quantity'] * item['price'] for item in items)

# Add a row for the total cost
table.append(['', '', 'مجموع قابل پرداخت:', total_cost])

# Generate the table output
table_output = tabulate(table, headers=['نام محصول', 'تعداد', 'قیمت واحد', 'قیمت کل'], tablefmt='grid', showindex=False)

# Create a PDF document
pdf_file = 'D:/sherkat/a.pdf'

c = canvas.Canvas(pdf_file, pagesize=letter)

# Set font and font size
font_path = 'D:/sherkat/Arial.ttf'
font_name = 'Arial'
font_size = 12
pdfmetrics.registerFont(TTFont(font_name, font_path))

# Write the table content to the PDF
x = 50
y = 750
line_height = 20

for line in table_output.split('\n'):
    c.drawCentredString(x, y, line)
    y -= line_height

# Save the PDF file
c.save()

print('The bill has been saved as a PDF.')
'''

from openpyxl import Workbook

# Create a new workbook
workbook = Workbook()

# Get the active sheet
sheet = workbook.active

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

# Calculate the total cost and generate the bill text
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
if x == "1":
    y = int(total_cost / 10)
    bill += f'حمل و نقل: {total_cost / 10} تومان\n'
elif x == "0":
    bill += f""
    y = 0
bill += '-----------------------\n'
bill += f'مجموع قابل پرداخت: {total_cost + y} تومان\n'
bill += '-----------------------\n'

# Write the bill text in different cells of the Excel sheet
row = 1
for item in items:
    quantity = item['quantity']
    price = item['price']
    item_cost = quantity * price
    #if quantity != 0:
    sheet.cell(row=row, column=1, value=item['name'])
    sheet.cell(row=row, column=2, value=price)
    sheet.cell(row=row, column=3, value=quantity)
    sheet.cell(row=row, column=4, value=item_cost)
    row += 1

# Save the workbook to the desired directory
file_path = 'D:/sherkat/example2.xlsx'
workbook.save(filename=file_path)
