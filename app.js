"use strict";
const video = document.querySelector("#replay");
const playBar = document.querySelector(".playbar");
const playButton = document.querySelector("#play");
const progress = document.querySelector("#progress");
const plot = document.querySelector("#plot");
const motion = matchMedia("(prefers-reduced-motion: reduce)");
const shot = {
  rescue: { offset: "+24", "one-read": [41.1, true], "no-read": [52.2, false] },
  loss: { offset: "−24", "one-read": [96.2, false], "no-read": [44.2, true] },
};
let currentCase = "rescue";
let branch = "one-read";
let frame = 0;
let paths;
let awaitingSeek = false;
let pausedByVisitor = false;
let visible = true;
let selectedTime = 0;
// Each clip holds the first and last simulation frames for readability.
const frameRate = 20;
const openingHold = 10;
const timeForStep = (step) => (openingHold + step + 0.01) / frameRate;
const allowAutomatic = () => !motion.matches && !navigator.connection?.saveData;
const nextCase = () => (currentCase === "rescue" ? "loss" : "rescue");

function reflectPlay() {
  const playing = !video.paused;
  playBar.classList.toggle("playing", playing);
  const action = playing ? "Pause" : "Play";
  playButton.setAttribute("aria-label", `${action} replay`);
  document.querySelector("#play-word").textContent = action;
}
function play() {
  video.play().catch(reflectPlay);
}
function selectReplay() {
  if (video.readyState >= 1) selectedTime = video.currentTime;
  awaitingSeek = true;
  currentCase = document.querySelector('[name="offset"]:checked').value;
  branch = document.querySelector('[name="branch"]:checked').value;
  const result = shot[currentCase];
  const [distance, success] = result[branch];
  document.querySelector("#distance").innerHTML =
    `${distance} <small>mm</small>`;
  const outcome = document.querySelector("#outcome");
  outcome.textContent = success ? "Push succeeds" : "Push fails";
  outcome.classList.toggle("loss", !success);
  document.querySelector("#offset-caption").textContent =
    `${result.offset} mm object offset`;
  document.querySelector("#switch-trace").textContent =
    `Show ${shot[nextCase()].offset} mm path`;
  video.setAttribute(
    "aria-label",
    `Sawyer push, ${result.offset} millimetre offset, ${branch.replace("-", " ")}. ${outcome.textContent}.`,
  );
  video.poster = `assets/videos/rss-${currentCase}-${branch}-poster.jpg`;
  video.src = `assets/videos/rss-sawyer-${currentCase}-${branch}-1080p.mp4`;
  video.autoplay = allowAutomatic() && !pausedByVisitor && visible;
  if (video.autoplay) play();
  drawPath();
}
function setFrame() {
  if (awaitingSeek) return;
  frame = Math.max(
    0,
    Math.min(
      149,
      Math.floor(video.currentTime * frameRate + 0.001) - openingHold,
    ),
  );
  progress.value = frame;
  progress.setAttribute("aria-valuetext", `Step ${frame} of 149`);
  document.querySelector("#clock").textContent = `${frame} / 149`;
  drawPath();
}
video.addEventListener("loadedmetadata", () => {
  video.currentTime = Math.min(selectedTime, video.duration - 0.05);
  awaitingSeek = false;
  setFrame();
});
video.addEventListener("play", reflectPlay);
video.addEventListener("pause", reflectPlay);
video.addEventListener("timeupdate", setFrame);
video.addEventListener("error", () => {
  const link = document.createElement("a");
  link.className = "native-file";
  link.href = video.src;
  link.textContent = "Open the replay MP4";
  document.querySelector(".screen .native-file")?.remove();
  video.after(link);
});
playButton.addEventListener("click", () => {
  if (video.paused) {
    pausedByVisitor = false;
    play();
  } else {
    pausedByVisitor = true;
    video.pause();
  }
});
progress.addEventListener("input", () => {
  const time = timeForStep(Number(progress.value));
  if (video.readyState >= 1) video.currentTime = time;
  else {
    selectedTime = time;
    video.preload = "metadata";
    video.load();
  }
});
for (const input of document.querySelectorAll(".choice input"))
  input.addEventListener("change", selectReplay);
document.querySelector("#switch-trace").addEventListener("click", () => {
  document.querySelector(`[name="offset"][value="${nextCase()}"]`).checked =
    true;
  selectReplay();
});
motion.addEventListener("change", () => {
  if (motion.matches) {
    video.autoplay = false;
    video.pause();
  }
});
function updateVisibility() {
  if (document.hidden || !visible) video.pause();
  else if (!pausedByVisitor && allowAutomatic()) play();
}
document.addEventListener("visibilitychange", updateVisibility);
new IntersectionObserver(([entry]) => {
  visible = entry.isIntersecting;
  updateVisibility();
}).observe(video);
video.controls = false;
playBar.hidden = false;
selectReplay();

function drawPosterTraces() {
  if (!paths) return;
  for (const [i, name] of ["rescue", "loss"].entries()) {
    const base = document.querySelector(`[data-poster-path="${name}"]`);
    let live = base.parentElement.querySelector(`[data-poster-live="${name}"]`);
    if (!live) {
      live = base.cloneNode();
      live.removeAttribute("data-poster-path");
      live.dataset.posterLive = name;
      live.classList.add("live-ink");
      base.after(live);
    }
    const steps = paths[name][branch].slice(0, frame + 1);
    live.setAttribute(
      "d",
      steps
        .map(
          ([x, y], index) => `${index ? "L" : "M"}${x + 59 + 149 * i} ${8 - y}`,
        )
        .join(" "),
    );
    live.style.opacity = name === currentCase ? "1" : ".45";
  }
}

function drawPath() {
  drawPosterTraces();
  if (!paths || !plot.clientWidth || !plot.clientHeight) return;
  const context = plot.getContext("2d");
  const width = plot.clientWidth,
    height = plot.clientHeight;
  const ratio = Math.min(2, devicePixelRatio || 1);
  if (
    plot.width !== Math.round(width * ratio) ||
    plot.height !== Math.round(height * ratio)
  ) {
    plot.width = Math.round(width * ratio);
    plot.height = Math.round(height * ratio);
  }
  context.setTransform(ratio, 0, 0, ratio, 0, 0);
  context.clearRect(0, 0, width, height);
  const scale = Math.min((width - 70) / 145, (height - 34) / 195);
  const xAt = (x) => width / 2 + (x - 4) * scale;
  const yAt = (y) => 14 + (8 - y) * scale;
  context.font = '11px "Instrument Sans", sans-serif';
  context.fillStyle = "#57574e";
  context.textAlign = "right";
  context.strokeStyle = "#ccc9bc";
  context.lineWidth = 1;
  context.setLineDash([]);
  for (const value of [0, -50, -100, -150]) {
    const y = yAt(value);
    context.beginPath();
    context.moveTo(xAt(-58), y);
    context.lineTo(xAt(70), y);
    context.stroke();
    context.fillText(`${value}`, xAt(-61), y + 3);
  }
  context.fillText("y mm", xAt(-61), height - 7);
  for (const route of ["no-read", "one-read"]) {
    const points = paths[currentCase][route];
    const color = route === "one-read" ? "#922c22" : "#385449";
    context.strokeStyle = color;
    context.fillStyle = color;
    context.lineWidth = 2.2;
    context.setLineDash(route === "one-read" ? [] : [5, 4]);
    context.beginPath();
    points.forEach(([x, y], index) => {
      if (!index) context.moveTo(xAt(x), yAt(y));
      else context.lineTo(xAt(x), yAt(y));
    });
    context.stroke();
    context.setLineDash([]);
    const [endX, endY] = points[points.length - 1];
    context.beginPath();
    context.arc(xAt(endX), yAt(endY), 2.6, 0, 2 * Math.PI);
    context.fill();
    if (route === branch) {
      context.strokeStyle = "#d64720";
      context.lineWidth = 3.5;
      context.beginPath();
      for (const [index, point] of points.slice(0, frame + 1).entries()) {
        const [px, py] = point;
        if (!index) context.moveTo(xAt(px), yAt(py));
        else context.lineTo(xAt(px), yAt(py));
      }
      context.stroke();
      const [x, y] = points[frame];
      context.beginPath();
      context.arc(xAt(x), yAt(y), 4.4, 0, 2 * Math.PI);
      context.fill();
      context.strokeStyle = "#f6f4ee";
      context.lineWidth = 1.5;
      context.stroke();
    }
  }
  context.setLineDash([]);
  context.strokeStyle = "#242722";
  context.lineWidth = 1.5;
  context.beginPath();
  context.arc(xAt(0), yAt(0), 4.4, 0, 2 * Math.PI);
  context.stroke();
}
fetch("assets/replay-paths.json")
  .then((response) => {
    if (!response.ok) throw Error();
    return response.json();
  })
  .then((data) => {
    paths = data;
    drawPath();
    new ResizeObserver(drawPath).observe(plot);
  })
  .catch(() => {
    const fallback = new Image();
    fallback.src = "assets/rss-paired-push.png";
    fallback.alt = "Object paths under mirrored offsets in layout 9123600.";
    plot.replaceWith(fallback);
  });
const notes = document.querySelector(".fieldnotes");
function syncFieldnotesVideos() {
  for (const clip of notes.querySelectorAll("video")) {
    if (notes.open) {
      if (!clip.hasAttribute("src")) {
        clip.poster = clip.dataset.poster;
        clip.src = clip.dataset.extrasrc;
      }
      clip.muted = true;
      clip.loop = true;
      if (allowAutomatic()) clip.play().catch(() => {});
    } else {
      clip.pause();
    }
  }
}
notes.addEventListener("toggle", syncFieldnotesVideos);
syncFieldnotesVideos();
document.querySelector("#copy").addEventListener("click", async (event) => {
  const button = event.currentTarget;
  try {
    await navigator.clipboard.writeText(
      document.querySelector("pre code").textContent,
    );
    button.textContent = "Copied";
  } catch {
    const range = document.createRange();
    range.selectNodeContents(document.querySelector("pre code"));
    const selection = getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    button.textContent = "Citation selected";
  }
});

const figureDialog = document.querySelector("#figure-dialog");
const figureImage = document.querySelector("#figure-large");
if (typeof figureDialog.showModal === "function") {
  document.querySelectorAll("a[data-zoom]").forEach((link) => {
    link.addEventListener("click", (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey)
        return;
      event.preventDefault();
      const image = link.querySelector("img");
      figureImage.src = link.href;
      figureImage.alt = image.alt;
      document.querySelector("#figure-description").textContent = image.alt;
      document.querySelector("#figure-original").href = link.href;
      figureDialog.showModal();
      document.querySelector("#figure-close").focus();
    });
  });
  document
    .querySelector("#figure-close")
    .addEventListener("click", () => figureDialog.close());
  figureDialog.addEventListener("click", (event) => {
    if (event.target !== figureDialog) return;
    const box = figureDialog.getBoundingClientRect();
    if (
      event.clientX < box.left ||
      event.clientX > box.right ||
      event.clientY < box.top ||
      event.clientY > box.bottom
    )
      figureDialog.close();
  });
}
