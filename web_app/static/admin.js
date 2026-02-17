const msg = document.getElementById("msg");

function upload() {
  const fileInput = document.getElementById("csvFile");
  const file = fileInput.files[0];

  if (!file) {
    msg.innerText = "Please select a CSV file";
    msg.className = "error";
    return;
  }

  if (!file.name.endsWith(".csv")) {
    msg.innerText = "Please select a valid CSV file";
    msg.className = "error";
    return;
  }

  const formData = new FormData();
  formData.append("dataset", file);

  msg.innerText = "Uploading and training model...";
  msg.className = "info";

  fetch("/upload", { 
    method: "POST", 
    body: formData 
  })
  .then(res => res.json())
  .then(data => {
    if (data.message) {
      msg.innerText = data.message;
      if (data.message.includes("Error") || data.message.includes("error")) {
        msg.className = "error";
      } else {
        msg.className = "success";
      }
    }
  })
  .catch(err => {
    console.error("Upload error:", err);
    msg.innerText = "Error uploading file";
    msg.className = "error";
  });
}
