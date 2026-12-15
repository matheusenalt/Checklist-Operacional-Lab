const form = document.querySelector("#inspection");
const result = document.querySelector("#result");
async function loadHistory() {
  const history = document.querySelector("#history");
  try {
    const response = await fetch("/historico");
    if (!response.ok) throw new Error("Histórico indisponível");
    const records = await response.json();
    history.replaceChildren(...records.map((record) => {
      const item = document.createElement("li");
      item.textContent = [record.registrado_em, record.estado, ...record.pendencias].join(" · ");
      return item;
    }));
  } catch {
    history.textContent = "Histórico indisponível.";
  }
}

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
    if (response.ok) await loadHistory();
  } catch {
    result.textContent = "Serviço indisponível. Tente novamente.";
  }
});

void loadHistory();
