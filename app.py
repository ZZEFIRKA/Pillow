from flask import Flask, render_template, request, send_file
from Pillow import ImageProcessor
from io import BytesIO
import base64

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/process', methods=['POST'])
def process_image():
    try:
        data = request.json
        image_data = data.get('image')
        operations = data.get('operations', {})
        
        image_bytes = base64.b64decode(image_data.split(',')[1])
        
        processor = ImageProcessor()
        processor.load_from_bytes(image_bytes)
        
        width = operations.get('width')
        height = operations.get('height')
        if width and height:
            processor.resize_image(width, height)
        
        angle = operations.get('rotate', 0)
        if angle != 0:
            processor.rotate_image(angle)
        
        filter_type = operations.get('filter')
        if filter_type == 'grayscale':
            processor.convert_to_grayscale()
        elif filter_type == 'blur':
            processor.apply_blur()
        elif filter_type == 'brightness':
            processor.adjust_brightness()
        
        text = operations.get('text')
        text_position = operations.get('textPosition', 'top')
        if text:
            processor.add_text(text, text_position)
        
        result_bytes = processor.get_bytes()
        result_base64 = base64.b64encode(result_bytes).decode('utf-8')
        
        return {'image': f'data:image/png;base64,{result_base64}'}
    except Exception as e:
        print(f"Error processing image: {e}")
        import traceback
        traceback.print_exc()
        return {'error': str(e)}, 500

@app.route('/download', methods=['POST'])
def download_image():
    data = request.json
    image_data = data.get('image')
    filename = data.get('filename', 'edited_image.png')
    
    image_bytes = base64.b64decode(image_data.split(',')[1])
    
    return send_file(
        BytesIO(image_bytes),
        mimetype='image/png',
        as_attachment=True,
        download_name=filename
    )

if __name__ == '__main__':
    app.run(debug=True, port=5000)

