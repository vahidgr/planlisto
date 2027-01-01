// Gives every scene its scroll progress, from 0 to 1, as the CSS variable --p.
// The style sheets do the rest. Without this script the page is complete and still.
(function () {
  "use strict";
  var root = document.documentElement;
  // A pinned scene needs room, so a phone held sideways gets the still page too.
  var still = matchMedia("(prefers-reduced-motion: reduce), (max-height: 32rem)");
  var scenes = [], frame = 0;

  function limit(value) { return Math.min(1, Math.max(0, value)); }

  function target(scene) {
    var box = scene.element.getBoundingClientRect(), height = innerHeight;
    if (scene.pins) return limit(-box.top / Math.max(1, box.height - height));
    if (scene.leaves) return limit(-box.top / (box.height * 0.8));
    return limit((height * 0.85 - box.top) / (box.height + height * 0.3));
  }

  function draw() {
    frame = 0;
    var moving = false;
    scenes.forEach(function (scene) {
      var goal = target(scene), rest = goal - scene.now;
      // Following with a short delay makes the steps of a mouse wheel smooth.
      var next = scene.now < 0 || Math.abs(rest) < 0.0005 ? goal : scene.now + rest * 0.22;
      if (next === scene.now) return;
      scene.now = next;
      scene.element.style.setProperty("--p", next.toFixed(4));
      if (next !== goal) moving = true;
    });
    if (moving) request();
  }

  function request() { if (!frame && root.classList.contains("motion")) frame = requestAnimationFrame(draw); }

  function splitWords(paragraph) {
    var text = paragraph.textContent, parts = text.split(/(?<=\s)/);
    if (parts.length < 8 && window.Intl && Intl.Segmenter) {
      parts = Array.from(new Intl.Segmenter(root.lang, { granularity: "word" }).segment(text), function (s) { return s.segment; });
    }
    paragraph.textContent = "";
    parts.forEach(function (part, index) {
      var word = document.createElement("span");
      word.textContent = part;
      word.style.setProperty("--w", index);
      paragraph.appendChild(word);
    });
    paragraph.style.setProperty("--n", parts.length);
  }

  // A link to one question, such as support#subscribe, shows its answer.
  function openAnswer() {
    var question = location.hash && document.getElementById(location.hash.slice(1));
    if (question && question.tagName === "DETAILS") question.open = true;
  }

  function choose() {
    root.classList.toggle("motion", !still.matches);
    request();
  }

  choose();
  document.addEventListener("DOMContentLoaded", function () {
    scenes = Array.from(document.querySelectorAll("[data-scene]"), function (element) {
      return { element: element, pins: element.dataset.scene === "pin", leaves: element.dataset.scene === "leave", now: -1 };
    });
    document.querySelectorAll(".statement p").forEach(splitWords);
    openAnswer();
    addEventListener("hashchange", openAnswer);
    var seen = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) { entry.target.classList.add("seen"); seen.unobserve(entry.target); }
      });
    }, { rootMargin: "0px 0px -12% 0px" });
    document.querySelectorAll("[data-reveal]").forEach(function (element) { seen.observe(element); });
    addEventListener("scroll", request, { passive: true });
    addEventListener("resize", request);
    still.addEventListener("change", choose);
    request();
  });
})();
