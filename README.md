Simple python script for preparing student-submitted slide decks for printing that avoids slides with dark backgrounds

Requires ghostscript on the path: `gs`

Usage: `python printer-prep.py slides.pdf`

Output is in `printable_{$INPUT}`, e.g., `printable_slides.pdf`.