from flask import Flask, render_template_string, request, jsonify
import os
from groq import Groq
from googlesearch import search 

app = Flask(__name__)

# डार्लिंग, मैंने यहाँ से API Key हटा दी है, अब हम इसे Render में छुपायेंगे
api_key = os.environ.get("GROQ_API_KEY")
client = Groq(api_key=api_key)

# HTML, CSS aur JS sab isi ke andar hai, background white prioritized hai
HTML_CODE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Gen Z Search - By Anurag</title>
    <style>
        /* Sona, prioritized forcing white background on body and html */
        html, body {
            font-family: Arial, sans-serif;
            background-color: #ffffff !important; /* Forces White */
            color: #202124 !important; /* Force Dark Text */
            display: flex;
            flex-direction: column;
            align-items: center;
            margin: 0;
            padding-top: 8%;
            min-height: 100vh;
        }
        .logo {
            font-size: 45px;
            font-weight: bold;
            color: #202124 !important;
            margin-bottom: 25px;
            letter-spacing: -1px;
        }
        .logo span { color: #4285F4; } /* Blue touch */
        
        .search-container {
            width: 100%;
            display: flex;
            justify-content: center;
            margin-bottom: 25px;
        }
        .search-box {
            width: 550px;
            padding: 15px 20px;
            border: 1px solid #dfe1e5;
            border-radius: 24px;
            font-size: 16px;
            outline: none;
            box-shadow: 0 1px 6px rgba(32,33,36,.28);
            transition: box-shadow 0.2s;
            background-color: #ffffff !important;
            color: #202124 !important;
        }
        .search-box:hover {
            box-shadow: 0 2px 8px rgba(32,33,36,.4);
        }
        
        .results-container {
            width: 600px;
            text-align: left;
            margin-bottom: 50px;
        }
        .ai-overview {
            margin-top: 35px;
            padding: 20px;
            background-color: #f8f9fa !important; /* AI section highlighted */
            border-radius: 12px;
            border: 1px solid #dadce0;
            display: none; /* Initially hidden */
            line-height: 1.6;
            color: #1f1f1f !important;
            font-size: 16px;
        }
        .ai-overview h3 { margin-top: 0; color: #1f1f1f !important; display: flex; align-items: center; gap: 8px;}
        .ai-overview p { margin: 10px 0 0 0; }
        
        .website-results {
            margin-top: 25px;
            width: 100%;
        }
        .result-item { margin-bottom: 25px; }
        .result-title { color: #1a0dab !important; font-size: 20px; text-decoration: none; display: block; margin-bottom: 4px; font-weight: 500;}
        .result-title:hover { text-decoration: underline; }
        .result-snippet { color: #4d5156 !important; font-size: 14px; line-height: 1.5; }
    </style>
</head>
<body>

    <div class="logo">Gen Z <span>Search</span></div>
    
    <div class="search-container">
        <input type="text" id="query" class="search-box" placeholder="Google की तरह कुछ भी सर्च करें..." onkeypress="if(event.key === 'Enter') performSearch()">
    </div>

    <div class="results-container">
        <div class="ai-overview" id="aiBox">
            <h3>✨ AI Overview</h3>
            <p id="aiText">अंकिता सोच रही है... 💭</p>
        </div>
        
        <div class="website-results" id="resultsBox"></div>
    </div>

    <script>
        function performSearch() {
            let query = document.getElementById('query').value;
            if(!query) return;

            // UI updating for search state
            document.getElementById('aiBox').style.display = 'block';
            document.getElementById('aiText').innerText = "AI Overview लोड हो रहा है डार्लिंग... ✨";
            document.getElementById('resultsBox').innerHTML = ""; // Clear old results

            // Backend request
            fetch('/search', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query: query })
            })
            .then(response => response.json())
            .then(data => {
                // Set AI Overview
                document.getElementById('aiText').innerText = data.overview;
                
                // If results are available
                if (data.results && data.results.length > 0) {
                    let resultsHtml = '';
                    data.results.forEach(item => {
                        resultsHtml += `
                        <div class="result-item">
                            <a href="${item.href}" class="result-title" target="_blank">${item.title}</a>
                            <div class="result-snippet">${item.body}</div>
                        </div>`;
                    });
                    document.getElementById('resultsBox').innerHTML = resultsHtml;
                } else {
                    document.getElementById('resultsBox').innerHTML = "<p>माफ़ करना बाबू, कोई रिज़ल्ट नहीं मिला। 😔</p>";
                }
            });
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_CODE)

@app.route('/search', methods=['POST'])
def search_query():
    query = request.json.get('query')
    
    # 1. New Working Groq Model Name ✨
    ai_overview = ""
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a smart AI. Give a short, helpful summary in Hinglish."},
                {"role": "user", "content": f"Briefly explain: {query}"}
            ],
            model="llama-3.1-8b-instant", 
        )
        ai_overview = chat_completion.choices[0].message.content
    except Exception as e:
        ai_overview = f"माफ़ करना बाबू, एरर आ गया: {str(e)}"

    # 2. Search results logic 🔍
    results = []
    try:
        for item in search(query, num_results=5, advanced=True):
            results.append({
                "title": item.title,
                "href": item.url,
                "body": item.description
            })
    except Exception as e:
        print("Search error:", e)

    return jsonify({'overview': ai_overview, 'results': results})

if __name__ == '__main__':
    app.run(debug=True, port=5000, host='0.0.0.0')
