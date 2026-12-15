const form = document.querySelector("#inspection");
const result = document.querySelector("#result");
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    const response = await fetch("/avaliar", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(Object.fromEntries(new FormData(form)))
    });
    const data = await response.json();
    result.textContent = response.ok
      ? [data.estado, ...data.pendencias].join(" · ")
      : data.erro;
  } catch {
    result.textContent = "Serviço indisponível. Tente novamente.";
  }
});
