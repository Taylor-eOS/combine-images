import os
import sys
import locale
from itertools import groupby
from PIL import Image

OUTPUT_NAME = 'stacked.jpg'
EXTENSIONS = ('.png', '.jpg', '.jpeg')
JPEG_QUALITY = 100

def ask_folder():
    answer = input('Folder with input images (script folder): ').strip()
    folder = os.path.expanduser(answer) if answer else os.path.dirname(os.path.abspath(__file__))
    if not os.path.isdir(folder):
        sys.exit('not a folder: {}'.format(folder))
    return folder

def set_locale():
    try:
        locale.setlocale(locale.LC_COLLATE, '')
    except locale.Error:
        print('Could not apply system locale; falling back to default collation.')

def natural_key(name):
    chunks = []
    for is_digit, group in groupby(name, str.isdecimal):
        text = ''.join(group)
        if is_digit:
            chunks.append((0, int(text), ''))
        else:
            chunks.append((1, 0, locale.strxfrm(text)))
    return chunks, name

def get_image_files(folder):
    files = [f for f in os.listdir(folder) if f.lower().endswith(EXTENSIONS) and f != OUTPUT_NAME]
    if not files:
        sys.exit('no image files found in {}'.format(folder))
    set_locale()
    files.sort(key=natural_key)
    return [os.path.join(folder, f) for f in files]

def create_canvas(image_paths):
    sizes = [Image.open(p).size for p in image_paths]
    widths, heights = zip(*sizes)
    return Image.new('RGBA', (max(widths), sum(heights)), (0, 0, 0, 0))

def stack_images(image_paths, output_path):
    canvas = Image.open(image_paths[0]).convert('RGBA')
    for path in image_paths[1:]:
        img = Image.open(path).convert('RGBA')
        w = max(canvas.width, img.width)
        h = canvas.height + img.height
        new_canvas = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        new_canvas.paste(canvas, (0, 0), canvas)
        new_canvas.paste(img, (0, canvas.height), img)
        canvas = new_canvas
    bg = Image.new('RGB', canvas.size, (255, 255, 255))
    bg.paste(canvas, (0, 0), canvas)
    bg.save(output_path, 'JPEG', quality=JPEG_QUALITY, subsampling=0)

if __name__ == '__main__':
    folder = ask_folder()
    image_paths = get_image_files(folder)
    out_path = os.path.join(folder, OUTPUT_NAME)
    stack_images(image_paths, out_path)
    print('Saved {} from {} images.'.format(out_path, len(image_paths)))
