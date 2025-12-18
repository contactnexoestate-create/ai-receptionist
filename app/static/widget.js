(() => {
  const button = document.createElement("div");
  button.innerText = "💬";
  button.style.position = "fixed";
  button.style.bottom = "20px";
  button.style.right = "20px";
  button.style.background = "#111";
  button.style.color = "#fff";
  button.style.width = "56px";
  button.style.height = "56px";
  button.style.borderRadius = "50%";
  button.style.display = "flex";
  button.style.alignItems = "center";
  button.style.justifyContent = "center";
  button.style.cursor = "pointer";
  button.style.zIndex = "9999";

  const box = document.createElement("div");
  box.style.position = "fixed";
  box.style.bottom = "90px";
  box.style.right = "20px";
  box.style.width = "320px";
  box.style.height = "420px";
  box.style.background = "#fff";
  box.style.border = "1px solid #ddd";
  box.style.borderRadius = "12px";
  box.style.display = "none";
  box.style.flexDirection = "column";
  box.style.zIndex = "9999";

  box.innerHTML = `
    <div style="padding:10px;font-weight:bold;border-bottom:1px solid #eee">
      AI Receptionist
    </div>
    <div id="msgs" style="flex:1;padding:10px;overflow:auto;font-size:14px"></div>
    <div style="padding:10px;border-top:1px solid #eee">
      <input id="msg" placeholder="Type here..." style="width:100%;padding:8px"/>
    </div>
  `;

  document.body.appendChild(button);
  document.body.appendChild(box);

  button.onclick = () => {
    box.style.display = box.style.display === "none" ? "flex" : "none";
  };

  const input = box.querySelector("#msg");
  const msgs = box.querySelector("#msgs");

  function add(text, user=false) {
    const div = document.createElement("div");
    div.style.marginBottom = "8px";
    div.style.textAlign = user ? "right" : "left";
    div.innerText = text;
    msgs.appendChild(div);
    msgs.scrollTop = msgs.scrollHeight;
  }

  add("Hi! How can I help you today?");

  input.addEventListener("keydown", async (e) => {
    if (e.key === "Enter") {
      const text = input.value;
      if (!text) return;
      input.value = "";
      add(text, true);

      const res = await fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text })
      });

      const data = await res.json();
      add(data.reply || "Thanks! Please use booking link.");
    }
  });
})();
