let dept = document.getElementById("department");
let currentTokenId = null;

// Load departments
fetch("/department/all")
.then(res => res.json())
.then(data => {
  data.forEach(d => {
    dept.innerHTML += 
      `<option value="${d.id}">${d.name}</option>`;
  });
});

// When department changes
dept.onchange = loadData;

function loadData() {

  let id = dept.value;

  if(!id) return;

  // queue
  fetch("/token/queue/" + id)
  .then(res => res.json())
  .then(queue => {

    let list = document.getElementById("queueList");
    list.innerHTML = "";

    queue.forEach(t => {
      let li = document.createElement("li");
    li.textContent = "Token " + t.token_number + " | Est: " + t.estimated_time + " min";
    if(t.emergency) li.classList.add("emergency");
    list.appendChild(li);
    });

  });

  //next patient
  fetch("/token/next/" + id)
.then(res => res.json())
.then(data => {

    let box = document.getElementById("nextPatient");
    let box2 = document.getElementById("nextPatient2");

    if(data && data.token_number){
        box.innerHTML = "Token " + data.token_number , 
        box2.innerHTML = "Patient id : " + data.token_id;
        currentTokenId = data.token_id;
    } else {
        box.innerHTML = "No patient";
        currentTokenId = null;
    }

  });

  // statistic
fetch("/token/analytics/" + id)
.then(res => res.json())
.then(stats => {

    let box = document.getElementById("statsBox");

    box.innerHTML =
        "Total: " + stats.total_patients +
        " | Waiting: " + stats.waiting_patients +
        " | Served: " + stats.served_patients +
        " | Emergency: " + stats.emergency_cases;

});


}

// Mark patient complete
function completePatient(){

  if(!currentTokenId){
    alert("No patient selected");
    return;
  }

  fetch("/token/complete/" + currentTokenId, {
    method: "PUT"
  })
  .then(() => {
    loadData();  
  });

}
