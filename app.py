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

    # THE FIX: Ensure spaces are safely encoded so Python doesn't crash (Error 500)
    target_url = target_url.replace(" ", "%20")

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

    # Detailed logging so Render tells us exactly what went wrong
    except urllib.error.HTTPError as e:
        print(f"GITHUB ERROR: {e.code} - {e.reason}") 
        return str(e), e.code
    except Exception as e:
        print(f"SERVER ERROR: {str(e)}")
        return str(e), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
