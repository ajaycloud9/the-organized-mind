'use strict';

// Fetch current weather for both cities from wttr.in.
// Returns: { campbell: { temp_c, temp_f, desc, code }, varanasi: { ... } }

const https = require('https');

const CITIES = [
  { key: 'campbell', query: 'Campbell,California,US' },
  { key: 'varanasi', query: 'Varanasi,Uttar+Pradesh,India' },
];

function fetchCity(query) {
  return new Promise((resolve, reject) => {
    const url = `https://wttr.in/${query}?format=j1`;
    const req = https.get(url, { headers: { 'User-Agent': 'curl/7.68.0' }, timeout: 10000 }, (res) => {
      let data = '';
      res.on('data', chunk => { data += chunk; });
      res.on('end', () => {
        try {
          const json = JSON.parse(data);
          const c = json.current_condition[0];
          const days = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];

          // Next 2 days forecast
          const forecast = (json.weather || []).slice(1, 3).map(day => {
            const d = new Date(day.date);
            const hourly = day.hourly || [];
            // Use midday (index 4 = 12:00) for representative code
            const midCode = hourly.length > 4 ? parseInt(hourly[4].weatherCode, 10) : 0;
            return {
              day: days[d.getUTCDay()],
              high: parseInt(day.maxtempC, 10),
              low: parseInt(day.mintempC, 10),
              code: midCode,
            };
          });

          resolve({
            temp_c: parseInt(c.temp_C, 10),
            temp_f: parseInt(c.temp_F, 10),
            desc: c.weatherDesc[0].value,
            code: parseInt(c.weatherCode, 10),
            forecast,
          });
        } catch (e) {
          reject(new Error(`Weather parse error for ${query}: ${e.message}`));
        }
      });
    });
    req.on('error', reject);
    req.on('timeout', () => { req.destroy(); reject(new Error(`Weather timeout for ${query}`)); });
  });
}

async function fetchWeather() {
  const results = await Promise.allSettled(CITIES.map(c => fetchCity(c.query)));

  const weather = {};
  CITIES.forEach((city, i) => {
    if (results[i].status === 'fulfilled') {
      weather[city.key] = results[i].value;
    } else {
      weather[city.key] = { temp_c: null, temp_f: null, desc: 'unavailable', code: 0, forecast: [] };
    }
  });

  return weather;
}

module.exports = { fetchWeather };
