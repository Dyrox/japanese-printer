import io
from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4, landscape

def draw_vertical_string(c, text, start_col, start_row, start_x, start_y, cell_w, cell_h, max_r, center_gap):
    current_col = start_col
    current_row = start_row
    
    # Prevents punctuation from starting a new column
    forbidden_chars = ['。', '、', '」', '』', '！', '？']
    
    for char in text:
        if current_row >= max_r:
            if char in forbidden_chars:
                # Squeeze punctuation below the last box
                pass 
            else:
                # Move to next column for normal characters
                current_col += 1
                current_row = 0
                
        gap_offset = center_gap if current_col >= 10 else 0
            
        x_pos = start_x - (current_col * cell_w) - gap_offset
        y_pos = start_y - (current_row * cell_h)
        
        c.drawString(x_pos, y_pos, char)
        current_row += 1
        
    return current_col

def create_manuscript(title, name, sakubun_text, template_path, output_path):
    pdfmetrics.registerFont(TTFont('Dyrox', 'Dyroxfont-Regular.otf'))
    
    packet = io.BytesIO()
    c = canvas.Canvas(packet, pagesize=landscape(A4))
    
    c.setFont('Dyrox', 14)
    
# --- UPDATE THESE VARIABLES ---
    start_x = 765         # Moves the starting column right
    start_y = 510         # Moves the starting row down
    cell_width = 35     # Increases horizontal space between columns
    cell_height = 23    # Increases vertical space between characters
    max_rows = 20       
    center_gap = 35       # Increases the middle binding jump
    # -------------------------------------------
    
    current_col = 0
    
    # 1. Draw Title
    if title.strip():
        draw_vertical_string(c, title, current_col, 3, start_x, start_y, cell_width, cell_height, max_rows, center_gap)
        current_col += 1
        
    # 2. Draw Name
    if name.strip():
        name_start_row = max(0, max_rows - len(name) - 1)
        draw_vertical_string(c, name, current_col, name_start_row, start_x, start_y, cell_width, cell_height, max_rows, center_gap)
        current_col += 1

    # 3. Draw Essay Text
    paragraphs = sakubun_text.split('\n')
    
    for para in paragraphs:
        if not para.strip():
            continue
        
        # Clean up any trailing whitespace/carriage returns before drawing
        current_col = draw_vertical_string(c, para.strip(), current_col, 1, start_x, start_y, cell_width, cell_height, max_rows, center_gap)
        current_col += 1 

    c.save()
    packet.seek(0)
    
    new_pdf = PdfReader(packet)
    template_pdf = PdfReader(open(template_path, "rb"))
    output = PdfWriter()
    
    page = template_pdf.pages[0]
    page.merge_page(new_pdf.pages[0])
    output.add_page(page)
    
    with open(output_path, "wb") as out_file:
        output.write(out_file)

# Execution
sample_title = "なつやすみ"
sample_name = "田中さん"
sample_sakubun = """
わたしはキノコが大好きです。
""".strip().replace(' ', '')

create_manuscript(sample_title, sample_name, sample_sakubun, "template.pdf", "output.pdf")