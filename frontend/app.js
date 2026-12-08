"use strict";

const NAMES = { C: "Celsius", F: "Fahrenheit", K: "Kelvin" };
const SYMBOLS = { C: "°C", F: "°F", K: " K" };

const form = document.getElementById("form");
const valueInput = document.getElementById("value");
const errorBox = document.getElementById("error");
const resultsBox = document.getElementById("results");
const summary = document.getElementById("summary");
const cards = document.getElementById("cards");
const submitBtn = form.querySelector("button");

function showError(message) {
  resultsBox.hidden = true;
  errorBox.textContent = message;
  errorBox.hidden = false;
}

function showResults({ input, results }) {
  errorBox.hidden = true;
  summary.textContent = `${input.value}${SYMBOLS[input.unit]} (${NAMES[input.unit]}) equals:`;
  cards.replaceChildren(
    ...Object.entries(results).map(([unit, val]) => {
      const box = document.createElement("div");
      const big = document.createElement("strong");
      big.textContent = `${Number(val).toFixed(2)}${SYMBOLS[unit]}`;
      const small = document.createElement("span");
      small.textContent = NAMES[unit];
      box.append(big, small);
      return box;
    })
  );
  resultsBox.hidden = false;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const raw = valueInput.value.trim();
  if (raw === "" || Number.isNaN(Number(raw))) {
    return showError("Please enter a valid number.");
  }
  const unit = form.elements["unit"].value;

  submitBtn.disabled = true;
  try {
    const res = await fetch("/api/convert", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ value: Number(raw), unit }),
    });
    const data = await res.json();
    if (!res.ok) return showError(data.error || "Something went wrong.");
    showResults(data);
  } catch {
    showError("Could not reach the server. Is it running?");
  } finally {
    submitBtn.disabled = false;
  }
});
