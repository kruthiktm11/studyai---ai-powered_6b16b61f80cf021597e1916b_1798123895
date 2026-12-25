let currentQuizId = null;
const form = document.getElementById("quizForm");
const errorBox = document.getElementById("error");
form.addEventListener("submit", async (e) => {
  e.preventDefault(); errorBox.textContent = "";
  const btn = document.getElementById("generateBtn"); btn.disabled = true; btn.textContent = "Generating...";
  try {
    const response = await fetch("/api/generate", {method:"POST", body:new FormData(form)});
    const data = await response.json(); if (!response.ok) throw new Error(data.error || "Could not generate quiz.");
    currentQuizId = data.quiz_id; document.getElementById("quizTitle").textContent = data.title;
    renderQuestions(data.questions);
    document.getElementById("setup").classList.add("hidden");
    document.getElementById("quizPanel").classList.remove("hidden");
    window.scrollTo(0,0);
  } catch(err) { errorBox.textContent = err.message; }
  finally { btn.disabled = false; btn.textContent = "Generate quiz"; }
});

function renderQuestions(questions) {
  const host = document.getElementById("questions"); host.innerHTML = "";
  questions.forEach((q, index) => {
    const box = document.createElement("div"); box.className = "question";
    const heading = document.createElement("h3"); heading.textContent = `${index+1}. ${q.question}`; box.appendChild(heading);
    const topic = document.createElement("div"); topic.className="topic"; topic.textContent = `Topic: ${q.topic || "General"} · ${q.type.replace("_"," ")}`; box.appendChild(topic);
    if (q.type === "short_answer") {
      const input = document.createElement("input"); input.type="text"; input.name=q.id; input.placeholder="Type your answer"; input.className="answer"; box.appendChild(input);
    } else {
      (q.options || []).forEach(opt => {
        const label = document.createElement("label"); label.className="option";
        const input = document.createElement("input"); input.type="radio"; input.name=q.id; input.value=opt;
        label.append(input, document.createTextNode(opt)); box.appendChild(label);
      });
    }
    host.appendChild(box);
  });
  host.addEventListener("change", updateProgress);
  host.addEventListener("input", updateProgress);
}
function updateProgress() {
  const names = [...new Set([...document.querySelectorAll("#questions input")].map(x=>x.name))];
  const answered = names.filter(n => [...document.querySelectorAll(`#questions [name="${CSS.escape(n)}"]`)].some(x => x.type==="radio" ? x.checked : x.value.trim()));
  document.getElementById("progress").textContent = `${answered.length} / ${names.length} answered`;
}
document.getElementById("answerForm").addEventListener("submit", async e => {
  e.preventDefault();
  const answers = {};
  [...new Set([...document.querySelectorAll("#questions input")].map(x=>x.name))].forEach(n => {
    const nodes = [...document.querySelectorAll(`#questions [name="${CSS.escape(n)}"]`)];
    const selected = nodes.find(x=>x.type==="radio" && x.checked);
    answers[n] = selected ? selected.value : (nodes[0]?.value || "");
  });
  const res = await fetch("/api/submit", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({quiz_id:currentQuizId,answers})});
  const data = await res.json(); if(!res.ok){alert(data.error || "Submission failed");return;}
  showResults(data); window.scrollTo(0,0);
});
function showResults(data) {
  document.getElementById("quizPanel").classList.add("hidden");
  document.getElementById("resultPanel").classList.remove("hidden");
  document.getElementById("score").textContent = `${data.score} / ${data.total} · ${data.percentage}%`;
  const weak = document.getElementById("weakTopics");
  weak.innerHTML = "<h3>Topics to revise</h3>";
  if (!data.weak_topics.length) weak.innerHTML += "<p class='good'>No weak topics identified in this attempt. Keep practising!</p>";
  else data.weak_topics.forEach(t => { const p=document.createElement("p");p.textContent=`${t.topic}: ${t.accuracy}% accuracy`;weak.appendChild(p);});
  const review = document.getElementById("review"); review.innerHTML="<h3>Answer review</h3>";
  data.results.forEach(r => {
    const item=document.createElement("div"); item.className=`review-item ${r.correct?"correct":"wrong"}`;
    const h=document.createElement("strong");h.textContent=(r.correct?"✓ ":"✗ ")+r.question;item.appendChild(h);
    const p=document.createElement("p");p.textContent=`Your answer: ${r.submitted || "Not answered"} · Correct answer: ${r.correct_answer}`;item.appendChild(p);
    const ex=document.createElement("p");ex.textContent=`Explanation: ${r.explanation}`;item.appendChild(ex);review.appendChild(item);
  });
}
