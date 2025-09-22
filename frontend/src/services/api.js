// src/services/api.js
// For Step 1 we mock. In Step 3 we’ll replace with real API calls.

export async function getRandomSituation() {
  const situations = [
    "Your project is behind schedule due to unclear requirements. How will you handle stakeholders and the team?",
    "A teammate publicly disagrees with your approach in a client demo. What do you do next?",
    "You receive conflicting priorities from two managers. How do you decide and communicate?",
    "An important feature is buggy 1 day before launch. Outline your plan.",
    "You discover a teammate made a serious mistake but is afraid to tell the manager. What’s your approach?"
  ];
  const idx = Math.floor(Math.random() * situations.length);
  return { question: situations[idx] };
}
