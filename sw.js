/* Network-first caching keeps deployed content fresh and allows offline study. */
const CACHE = "civics128-v3";
const ASSETS = [
  "./", "./index.html", "./styles.css", "./config.js", "./questions.js", "./license.js", "./app.js", "./filing.js",
  "./unlock.html", "./unlock.js", "./favicon.svg", "./manifest.webmanifest",
  "./128-civics-questions-study-guide.html", "./2025-civics-practice-test.html", "./2025-vs-2008-civics-test.html",
  "./65-20-civics-exemption-guide.html", "./current-officials-2026-2027.html", "./naturalization-interview-checklist.html", "./sources.html",
  "./civics-practice-by-topic.html", "./printable-civics-flashcards.html", "./how-to-study-for-the-2025-civics-test.html",
  "./civics-test-in-your-language.html", "./failed-civics-test-second-interview.html", "./naturalization-reading-writing-vocabulary.html",
  "./civics-questions-with-more-than-one-answer.html", "./topic-practice.js", "./printables.js"
];
self.addEventListener("install", event => {
  event.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE && k.startsWith("civics128-")).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", event => {
  const req = event.request;
  const url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== self.location.origin) return;
  event.respondWith(
    fetch(req).then(res => {
      if (res.ok && !url.searchParams.has("session_id")) {
        const copy = res.clone();
        caches.open(CACHE).then(c => c.put(req, copy));
      }
      return res;
    }).catch(() => caches.match(req, { ignoreSearch: req.mode === "navigate" }).then(hit => hit || (req.mode === "navigate" ? caches.match("./index.html") : Response.error())))
  );
});
