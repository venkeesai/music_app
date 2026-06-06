from flask import Flask, request, Response
import urllib.request
import urllib.error

app = Flask(__name__)

@app.route('/')
def home():
    return "Render Proxy is Online!"

@app.route('/stream')
def stream():
    target_url = request.args.get('url')
    if not target_url:
        return "Error: No URL provided", 400

    try:
        # Disguise as a browser to prevent GitHub from blocking the download
        headers = {'User-Agent': 'Mozilla/5.0'}
        req = urllib.request.Request(target_url, headers=headers)
        response = urllib.request.urlopen(req)
        
        # Generator to stream the heavy file in tiny 4KB chunks
        def generate():
            while True:
                chunk = response.read(4096) 
                if not chunk:
                    break
                yield chunk

        return Response(generate(), mimetype='audio/wav')

    except Exception as e:
        return str(e), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
