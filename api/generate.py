import os
import json
import http.server
import urllib.request

class handler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        # 1. Read incoming user data
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        user_input = json.loads(post_data.decode('utf-8'))
        concept = user_input.get('concept', 'General Business')

        # 2. Define the hidden system prompt layout
        system_instructions = (
            "You are an expert logo designer and prompt engineer for text-to-image AIs like Midjourney and DALL-E 3. "
            f"The user wants a logo/brand asset for: '{concept}'. "
            "Generate exactly 5 highly detailed, distinct prompt options. "
            "Focus heavily on minimalist, elegant, clean vector aesthetics, solid backgrounds, and clear geometric shapes. "
            "Format your response as a clean, raw JSON array of strings containing exactly 5 items, with no markdown block text."
        )

        # 3. Prepare payload for Gemini API
        api_key = os.environ.get("GEMINI_API_KEY")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
        
        payload = {
            "contents": [{
                "parts": [{"text": system_instructions}]
            }]
        }

        # 4. Make the HTTP request to Google's servers
        req = urllib.request.Request(
            url, 
            data=json.dumps(payload).encode('utf-8'), 
            headers={'Content-Type': 'application/json'}
        )
        
        try:
            with urllib.request.urlopen(req) as response:
                result = json.loads(response.read().decode('utf-8'))
                # Extract text out of Gemini's default response structure
                ai_response_text = result['candidates'][0]['content']['parts'][0]['text']
                
                # Send response back to our frontend browser
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*') # Permits frontend cross-origin requests
                self.end_headers()
                self.wfile.write(ai_response_text.encode('utf-8'))
                
        except Exception as e:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))