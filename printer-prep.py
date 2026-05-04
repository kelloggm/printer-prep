import fitz  # PyMuPDF
import subprocess
import os

def process_mixed_pdf(input_pdf, output_pdf, threshold=128):
    doc = fitz.open(input_pdf)
    temp_files = []
    
    print(f"Analyzing {len(doc)} pages...")

    for page_num in range(len(doc)):
        page = doc[page_num]
        
        # 1. Determine if the page is dark
        # Render a tiny grayscale version of the page to check brightness
        pix = page.get_pixmap(colorspace=fitz.csGRAY, matrix=fitz.Matrix(0.1, 0.1))
        
        # Calculate mean brightness (0 is black, 255 is white)
        avg_brightness = sum(pix.samples) / len(pix.samples)
        
        temp_page_path = f"temp_page_{page_num}.pdf"
        temp_files.append(temp_page_path)
        
        # Extract just this one page
        single_page_doc = fitz.open()
        single_page_doc.insert_pdf(doc, from_page=page_num, to_page=page_num)
        single_page_doc.save("temp_single.pdf")
        single_page_doc.close()

        if avg_brightness < threshold:
            # 2. Page is dark: Invert it using PyMuPDF
            print(f"Page {page_num + 1}: Dark detected ({avg_brightness:.1f}). Inverting...")
            inv_pix = page.get_pixmap(colorspace=fitz.csGRAY, matrix=fitz.Matrix(2, 2))
            inv_pix.invert_irect(inv_pix.irect)
            inv_doc = fitz.open()
            inv_page = inv_doc.new_page(width=page.rect.width, height=page.rect.height)
            inv_page.insert_image(inv_page.rect, pixmap=inv_pix)
            inv_doc.save(temp_page_path)
            inv_doc.close()
        else:
            # 3. Page is light: Just convert to Grayscale to save color ink
            print(f"Page {page_num + 1}: Light detected ({avg_brightness:.1f}). Greyscaling...")
            subprocess.run([
                "gs", "-sDEVICE=pdfwrite", "-dColorConversionStrategy=/Gray", 
                "-dProcessColorModel=/DeviceGray", "-o", temp_page_path, 
                "-f", "temp_single.pdf"
            ], stdout=subprocess.DEVNULL)

    # 4. Merge pages back together
    print("Merging pages...")
    subprocess.run(["gs", "-sDEVICE=pdfwrite", "-o", output_pdf] + temp_files)

    # Cleanup
    for f in temp_files + ["temp_single.pdf"]:
        if os.path.exists(f):
            os.remove(f)
    
    print(f"Done! Final PDF: {output_pdf}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python printer-prep.py input.pdf")
    else:
        process_mixed_pdf(sys.argv[1], "printable_" + sys.argv[1])
