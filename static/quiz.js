async function loadQuiz() {
  const resp = await fetch(`/api/get_quiz?skill=${encodeURIComponent(SKILL)}`);
  const data = await resp.json();

  const area = document.getElementById("quiz-area");
  if (data.error) {
    area.innerHTML = `<p class="error">${data.error}</p>`;
    return;
  }

  window.questions = data.questions;
  renderQuiz(window.questions);
}

function renderQuiz(questions) {
  const area = document.getElementById("quiz-area");
  area.innerHTML = "";
  const form = document.createElement("form");

  questions.forEach((q, idx) => {
    const qdiv = document.createElement("div");
    qdiv.className = "question fade-in";
    qdiv.innerHTML = `<p><strong>Q${idx + 1}.</strong> ${q.prompt}</p>`;

    if (q.type === "mcq") {
      q.options.forEach(opt => {
        const label = document.createElement("label");
        label.className = "opt";
        const radio = document.createElement("input");
        radio.type = "radio";
        radio.name = `q_${q.id}`;
        radio.value = opt.label;
        label.appendChild(radio);
        label.appendChild(document.createTextNode(` ${opt.label}. ${opt.text}`));
        qdiv.appendChild(label);
        qdiv.appendChild(document.createElement("br"));
      });
    } else if (q.type === "input") {
      const input = document.createElement("input");
      input.type = "text";
      input.id = `q_${q.id}`;
      input.placeholder = "Type your answer here";
      input.className = "input-answer";
      qdiv.appendChild(input);
    }

    form.appendChild(qdiv);
  });

  area.appendChild(form);
  document.getElementById("submit-btn").style.display = "inline-block";
  document.getElementById("submit-btn").onclick = submitQuiz;
}

async function submitQuiz() {
  const answers = {};
  window.questions.forEach(q => {
    if (q.type === "mcq") {
      const sel = document.querySelector(`input[name="q_${q.id}"]:checked`);
      answers[q.id] = sel ? sel.value : null;
    } else {
      const inp = document.getElementById(`q_${q.id}`);
      answers[q.id] = inp ? inp.value.trim() : "";
    }
  });

  const resp = await fetch("/api/submit", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ answers })
  });
  const data = await resp.json();
  showResult(data);
}

function showResult(data) {
  const area = document.getElementById("result");
  area.innerHTML = `
    <div class="result-box fade-in">
      <h2>Score: ${data.score} / ${data.total}</h2>
      <p class="summary">${data.score >= data.total / 2 ? "Nice one " : "You got this next time "}</p>
      <ol>
       ${data.details.map(d => 
         `<li class="${d.correct_bool ? "correct" : "wrong"}">
          Q${d.id}: Your answer = ${d.picked || "(blank)"}, 
          Correct = ${d.correct} ${d.correct_bool ? "✅" : "❌"}
         </li>`
       ).join("")}
     </ol>
      <div class="buttons">
        <button id="retry-btn">Try Again</button>
        <button id="home-btn">Back to Home</button>
      </div>
    </div>
  `;
  document.getElementById("submit-btn").style.display = "none";

  document.getElementById("retry-btn").onclick = () => window.location.reload();
  document.getElementById("home-btn").onclick = () => window.location.href = "/";
}


