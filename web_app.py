from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from urllib.parse import parse_qs, urlparse
import webbrowser
from model_builder import predict_price

HOST = "127.0.0.1"
PORT = 8000

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>House Price Predictor</title>
  <style>
    * { box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif; }
    body {
      margin: 0;
      background: #FBF9F5;
      color: #102A43;
      padding: 24px;
    }
    .container {
      max-width: 900px;
      margin: 0 auto;
    }
    h1 { margin: 0 0 4px; font-size: 30px; letter-spacing: -0.02em; }
    .subtitle { margin: 0 0 18px; color: #486581; font-size: 15px; }
    .grid {
      display: grid;
      grid-template-columns: 1.3fr 1fr;
      gap: 16px;
      align-items: stretch;
    }
    .right-col {
      display: flex;
      flex-direction: column;
      gap: 16px;
    }
    .card {
      background: #FFFFFF;
      border: 1px solid #D9E2EC;
      border-radius: 14px;
      padding: 18px 20px;
    }
    .card h2 {
      margin: 0 0 14px;
      font-size: 17px;
      color: #102A43;
    }
    .slider-group { margin-bottom: 14px; }
    .slider-group:last-child { margin-bottom: 0; }
    .slider-header {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      margin-bottom: 6px;
      font-size: 15px;
    }
    .slider-val { font-weight: 700; font-size: 16px; color: #1D4ED8; }
    input[type="range"] {
      width: 100%;
      accent-color: #1D4ED8;
      cursor: pointer;
    }
    .row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 6px 0;
      border-bottom: 1px solid #F0F4F8;
      font-size: 15px;
    }
    .row:last-child { border-bottom: none; padding-bottom: 0; }
    select {
      padding: 6px 12px;
      border-radius: 8px;
      border: 1px solid #BCCCDC;
      background: #F8FAFC;
      color: #102A43;
      font-size: 14px;
      font-weight: 500;
      min-width: 110px;
    }
    .price-card {
      background: #EFF6FF;
      border: 1px solid #BFDBFE;
      border-radius: 14px;
      padding: 18px 20px;
      flex: 1;
      display: flex;
      flex-direction: column;
      justify-content: center;
    }
    .price-label {
      font-size: 12px;
      letter-spacing: 0.08em;
      font-weight: 700;
      color: #486581;
    }
    .price-value {
      font-size: 38px;
      font-weight: 800;
      letter-spacing: -0.02em;
      color: #102A43;
      margin: 6px 0;
    }
    .hint { font-size: 13px; color: #486581; margin: 0; }
  </style>
</head>
<body>
  <div class="container">
    <h1>House Price Predictor</h1>
    <p class="subtitle">Move any slider or change an option to call the trained regression model live.</p>

    <div class="grid">
      <div class="card">
        <h2>Property Size &amp; Rooms</h2>

        <div class="slider-group">
          <div class="slider-header"><span>Area (sq ft)</span><span class="slider-val" id="area_val">5,000</span></div>
          <input id="area" type="range" min="1500" max="16500" step="100" value="5000" />
        </div>

        <div class="slider-group">
          <div class="slider-header"><span>Bedrooms</span><span class="slider-val" id="bedrooms_val">4</span></div>
          <input id="bedrooms" type="range" min="1" max="6" step="1" value="4" />
        </div>

        <div class="slider-group">
          <div class="slider-header"><span>Bathrooms</span><span class="slider-val" id="bathrooms_val">2</span></div>
          <input id="bathrooms" type="range" min="1" max="4" step="1" value="2" />
        </div>

        <div class="slider-group">
          <div class="slider-header"><span>Stories</span><span class="slider-val" id="stories_val">3</span></div>
          <input id="stories" type="range" min="1" max="4" step="1" value="3" />
        </div>

        <div class="slider-group">
          <div class="slider-header"><span>Parking Spaces</span><span class="slider-val" id="parking_val">0</span></div>
          <input id="parking" type="range" min="0" max="3" step="1" value="0" />
        </div>
      </div>

      <div class="right-col">
        <div class="card">
          <h2>Features &amp; Location</h2>
          <div class="row"><span>Main Road</span><select id="mainroad"><option value="yes" selected>yes</option><option value="no">no</option></select></div>
          <div class="row"><span>Guest Room</span><select id="guestroom"><option value="no" selected>no</option><option value="yes">yes</option></select></div>
          <div class="row"><span>Basement</span><select id="basement"><option value="yes" selected>yes</option><option value="no">no</option></select></div>
          <div class="row"><span>Air Conditioning</span><select id="airconditioning"><option value="no" selected>no</option><option value="yes">yes</option></select></div>
          <div class="row"><span>Preferred Area</span><select id="prefarea"><option value="yes" selected>yes</option><option value="no">no</option></select></div>
        </div>

        <div class="price-card">
          <div class="price-label">PREDICTED PRICE</div>
          <div class="price-value" id="price_out">...</div>
          <p class="hint">Powered by your saved model in <code>model.joblib</code>.</p>
        </div>
      </div>
    </div>
  </div>

  <script>
    const sliderIds = ["area", "bedrooms", "bathrooms", "stories", "parking"];
    const selectIds = ["mainroad", "guestroom", "basement", "airconditioning", "prefarea"];

    async function updatePrice() {
      const params = new URLSearchParams();
      for (const id of sliderIds) {
        const el = document.getElementById(id);
        document.getElementById(id + "_val").textContent = Number(el.value).toLocaleString();
        params.set(id, el.value);
      }
      for (const id of selectIds) {
        params.set(id, document.getElementById(id).value);
      }
      const res = await fetch("/predict?" + params.toString());
      const data = await res.json();
      document.getElementById("price_out").textContent = Number(data.price).toLocaleString(undefined, { maximumFractionDigits: 0 });
    }

    [...sliderIds, ...selectIds].forEach(id => {
      document.getElementById(id).addEventListener("input", updatePrice);
      document.getElementById(id).addEventListener("change", updatePrice);
    });

    updatePrice();
  </script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):

  def do_GET(self):
    parsed = urlparse(self.path)
    if parsed.path == "/predict":
      q = parse_qs(parsed.query)
      price = predict_price(
          area=float(q.get("area", ["5000"])[0]),
          bedrooms=int(q.get("bedrooms", ["4"])[0]),
          bathrooms=int(q.get("bathrooms", ["2"])[0]),
          stories=int(q.get("stories", ["3"])[0]),
          parking=int(q.get("parking", ["0"])[0]),
          mainroad=q.get("mainroad", ["yes"])[0],
          guestroom=q.get("guestroom", ["no"])[0],
          basement=q.get("basement", ["yes"])[0],
          airconditioning=q.get("airconditioning", ["no"])[0],
          prefarea=q.get("prefarea", ["yes"])[0],
      )
      body = json.dumps({"price": price}).encode("utf-8")
      self.send_response(200)
      self.send_header("Content-Type", "application/json")
      self.send_header("Content-Length", str(len(body)))
      self.end_headers()
      self.wfile.write(body)
    else:
      body = HTML_PAGE.encode("utf-8")
      self.send_response(200)
      self.send_header("Content-Type", "text/html; charset=utf-8")
      self.send_header("Content-Length", str(len(body)))
      self.end_headers()
      self.wfile.write(body)

  def log_message(self, format, *args):
    return


if __name__ == "__main__":
  url = f"http://{HOST}:{PORT}"
  print(f"Running at {url} — press Ctrl+C to stop.")
  webbrowser.open(url)
  HTTPServer((HOST, PORT), Handler).serve_forever()