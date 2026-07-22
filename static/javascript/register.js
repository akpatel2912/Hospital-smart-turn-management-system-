const departmentSelect = document.getElementById("department");

// Load departments when page opens
async function loadDepartments() {

  try {

    const res = await fetch("/department/all");
    const data = await res.json();

    departmentSelect.innerHTML =
      '<option value="">Select Department</option>';

    data.forEach(dep => {

      const option = document.createElement("option");
      option.value = dep.id;
      option.textContent = dep.name;

      departmentSelect.appendChild(option);

    });

  } catch (err) {
    console.log("Department load error:", err);
  }
}


// Register patient + generate token
async function register() {

  const name = document.getElementById("name").value;
  const age = document.getElementById("age").value;
  const phone = document.getElementById("phone").value;
  const dept = departmentSelect.value;

  if (!dept) {
    alert("Please select a department");
    return;
  }

  // Add patient
  const pRes = await fetch("/patient/add", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, age, phone })
  });

  const pData = await pRes.json();

  if (pData.error) {
    alert(pData.error);
    return;
  }

  // Generate token
  const tRes = await fetch("/token/genrate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      patient_id: pData.patient_id,
      department_id: dept
    })
  });

  const tData = await tRes.json();

  document.getElementById("result").innerHTML =
    "🎟 Your Token: <b>" + tData.token_number + "</b>";
}


// Load departments automatically
window.onload = loadDepartments;
