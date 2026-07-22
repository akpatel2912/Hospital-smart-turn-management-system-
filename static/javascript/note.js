//to add new department from   -->   http://127.0.0.1:5000/department/all 

fetch("/department/add", {
    method: "POST",
    headers: {
        "Content-Type": "application/json"
    },
    body: JSON.stringify({
        name: "Surgical"
    })
})
.then(res => res.json())
.then(data => console.log(data));