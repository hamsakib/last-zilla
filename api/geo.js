// Returns the visitor's approximate location from Vercel's IP geolocation headers.
// Nothing is stored here; the page turns the coordinates into a zilla.
export const config = { runtime: "edge" };

export default function handler(req) {
  const get = (k) => {
    const v = req.headers.get(k);
    if (!v) return null;
    try { return decodeURIComponent(v); } catch { return v; }
  };
  const num = (k) => { const n = parseFloat(get(k)); return Number.isFinite(n) ? n : null; };
  const body = {
    country: get("x-vercel-ip-country"),
    region: get("x-vercel-ip-country-region"),
    city: get("x-vercel-ip-city"),
    lat: num("x-vercel-ip-latitude"),
    lon: num("x-vercel-ip-longitude"),
  };
  return new Response(JSON.stringify(body), {
    headers: { "content-type": "application/json", "cache-control": "no-store" },
  });
}
