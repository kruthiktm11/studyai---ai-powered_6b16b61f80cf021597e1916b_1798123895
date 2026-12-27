const $ = id => document.getElementById(id);
async function api(path, options={}) {
  const response = await fetch(path, {headers:{"Content-Type":"application/json"}, ...options});
  const data = await response.json().catch(()=>({error:"The server returned an unreadable response."}));
  if (!response.ok) throw new Error(data.error || `Request failed (${response.status})`);
  return data;
}
async function checkHealth(){
  try { const h=await api("/health"); $("health").textContent=`Service ${h.status} · database ${h.database}`; }
  catch(e){ $("health").textContent="Service unavailable"; }
}
async function refreshAnalytics(){
  try {
    const data=await api("/api/analytics");
    $("average").textContent=`${data.overall_average}%`;
    $("attempts").textContent=data.attempts;
    const root=$("analytics"); root.replaceChildren();
    if(!data.by_topic.length){root.innerHTML='<p class="muted">No quiz results yet. Record a quiz to see your progress.</p>';return;}
    data.by_topic.forEach(item=>{
      const row=document.createElement("div");row.className="bar-row";
      const name=document.createElement("span");name.textContent=item.topic;
      const track=document.createElement("div");track.className="track";
      const fill=document.createElement("div");fill.className="fill";fill.style.width=`${item.average_score}%`;track.append(fill);
      const score=document.createElement("strong");score.textContent=`${item.average_score}%`;
      row.append(name,track,score);root.append(row);
    });
  } catch(e){ $("analytics").textContent=e.message; }
}
$("makePlan").addEventListener("click",async()=>{
  const btn=$("makePlan");btn.disabled=true;
  try{
    const topics=$("topics").value.split(",").map(x=>x.trim()).filter(Boolean);
    const weak=$("weak").value.split(",").map(x=>x.trim()).filter(Boolean);
    const data=await api("/api/schedule",{method:"POST",body:JSON.stringify({topics,weak_topics:weak,days:$("days").value})});
    const root=$("schedule");root.replaceChildren();
    data.plan.forEach(item=>{
      const el=document.createElement("div");el.className="plan-item";
      const title=document.createElement("strong");title.textContent=`Day ${item.day} · ${item.focus}`;
      const detail=document.createElement("span");detail.textContent=`${item.date} · ${item.minutes} minutes · ${item.activity}`;
      el.append(title,detail);root.append(el);
    });
  }catch(e){$("schedule").textContent=e.message;}
  finally{btn.disabled=false;}
});
$("saveQuiz").addEventListener("click",async()=>{
  const msg=$("quizMessage");
  try{
    const data=await api("/api/quiz-results",{method:"POST",body:JSON.stringify({topic:$("quizTopic").value,correct:$("correct").value,total:$("total").value})});
    msg.className="message";msg.textContent=`Saved: ${data.score}% for ${data.topic}.`;await refreshAnalytics();
  }catch(e){msg.className="message error";msg.textContent=e.message;}
});
$("refresh").addEventListener("click",refreshAnalytics);
checkHealth();refreshAnalytics();
