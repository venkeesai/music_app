from flask import Flask, request, Response
import urllib.request
import urllib.error

app = Flask(__name__)

@app.route('/')
def home():
    return "Render Proxy is Online! Wake up successful."

@app.route('/stream')
def stream():
    target_url = request.args.get('url')
    if not target_url:
        return "Error: No URL provided", 400

    try:
        # Disguise the server as a web browser so GitHub allows the download
        headers = {'User-Agent': 'Mozilla/5.0'}
        req = urllib.request.Request(target_url, headers=headers)
        response = urllib.request.urlopen(req)
        
        # Stream the file down to the ESP32 in safe, 4KB chunks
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
