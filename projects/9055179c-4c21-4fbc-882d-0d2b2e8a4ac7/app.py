from flask import Flask, render_template
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

@app.route('/')
def hello():
    return render_template('index.html', message='Hello, World!')

@app.errorhandler(404)
def not_found(error):
    app.logger.info(f'Page not found: {error}')
    return '<h1>Page Not Found</h1>', 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3000, debug=False)