'''
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Register and embed the Persian font
font_path = 'D:/sherkat/XB-Niloofar.ttf'
font_name = 'XB-Niloofar'

pdfmetrics.registerFont(TTFont(font_name, font_path))

# Create a canvas and set the font
c = canvas.Canvas('D:/sherkat/bill.pdf', pagesize=letter)
c.setFont(font_name, 12)

# Write Persian text
c.drawString(100, 100, "متن فارسی")

# Save the PDF file
c.save()
'''
'''
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import arabic_reshaper

# Create a canvas
c = canvas.Canvas('D:/sherkat/bill.pdf', pagesize=letter)

# Define the Persian text
persian_text = "متن فارسی"

# Reshape the Persian text
reshaped_text = arabic_reshaper.reshape(persian_text)

# Set the font and write the Persian text
c.setFont("Helvetica", 12)
c.drawString(100, 100, reshaped_text)

# Save the PDF file
c.save()
'''
x = 'D:/sherkat/XB-Niloofar.ttf'
from PIL import Image, ImageDraw, ImageFont

# Define the text
text = "absdfafjolf"

# Set the font and size
font_path = x
font_size = 50
font = ImageFont.truetype(font_path, font_size)

# Create a blank image with a white background
image_width = 500
image_height = 500
image = Image.new('RGB', (image_width, image_height), color='white')

# Create a drawing object
draw = ImageDraw.Draw(image)

# Determine the size of the text
text_width, text_height = draw.textsize(text, font=font)

# Determine the position where you want to add the text
text_x = (image_width - text_width) // 2
text_y = (image_height - text_height) // 2

# Draw the text on the image
draw.text((text_x, text_y), text, font=font, fill='black')

# Save the image as PNG
image.save('output.png')
