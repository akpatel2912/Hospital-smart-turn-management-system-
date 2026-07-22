async function loadDepartments() {

  const res = await fetch("/department/all");
  const data = await res.json();

  const select = document.getElementById("department");

  data.forEach(d => {
    const opt = document.createElement("option");
    opt.value = d.id;
    opt.text = d.name;
    select.appendChild(opt);
  });
}

async function loadDisplay() {

  const dept = department.value;

  if (!dept) return;

  const res = await fetch("/token/queue/" + dept);
  const data = await res.json();

  if (data.length === 0) {
    current.innerText = "No Patients";
    waiting.innerText = "";
    return;
  }

  current.innerText =
    "Now Serving: " + data[0].token_number;

  waiting.innerText =
    "Waiting: " + (data.length - 1);
}


loadDepartments();
setInterval(loadDisplay, 3000);
setInterval(loadQueue, 5000);

