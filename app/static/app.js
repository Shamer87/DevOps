const form = document.querySelector("#note-form");
const titleInput = document.querySelector("#title");
const contentInput = document.querySelector("#content");
const notesContainer = document.querySelector("#notes");
const message = document.querySelector("#message");
const submitButton = document.querySelector("#submit-button");
const cancelButton = document.querySelector("#cancel-button");
const refreshButton = document.querySelector("#refresh-button");

let editingId = null;

function showMessage(text, isError = false) {
  message.textContent = text;
  message.classList.toggle("error", isError);
}

function resetForm() {
  editingId = null;
  form.reset();
  submitButton.textContent = "Додати нотатку";
  cancelButton.hidden = true;
}

async function requestJson(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (!response.ok) {
    throw new Error("Запит не виконано. Спробуй ще раз.");
  }

  if (response.status === 204) {
    return null;
  }

  return response.json();
}

function renderNotes(notes) {
  if (notes.length === 0) {
    notesContainer.innerHTML = '<div class="empty">Поки немає нотаток. Створи першу вище.</div>';
    return;
  }

  notesContainer.innerHTML = "";
  for (const note of notes) {
    const article = document.createElement("article");
    article.className = "note";
    article.innerHTML = `
      <h3></h3>
      <p></p>
      <div class="note-actions">
        <button class="secondary" type="button" data-action="edit">Редагувати</button>
        <button class="secondary" type="button" data-action="delete">Видалити</button>
      </div>
    `;

    article.querySelector("h3").textContent = note.title;
    article.querySelector("p").textContent = note.content;
    article.querySelector('[data-action="edit"]').addEventListener("click", () => {
      editingId = note.id;
      titleInput.value = note.title;
      contentInput.value = note.content;
      submitButton.textContent = "Зберегти зміни";
      cancelButton.hidden = false;
      titleInput.focus();
      showMessage("Редагуємо вибрану нотатку.");
    });
    article.querySelector('[data-action="delete"]').addEventListener("click", async () => {
      await requestJson(`/notes/${note.id}`, { method: "DELETE" });
      showMessage("Нотатку видалено.");
      await loadNotes();
    });

    notesContainer.append(article);
  }
}

async function loadNotes() {
  try {
    const notes = await requestJson("/notes");
    renderNotes(notes);
  } catch (error) {
    showMessage(error.message, true);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = {
    title: titleInput.value.trim(),
    content: contentInput.value.trim(),
  };

  if (!payload.title || !payload.content) {
    showMessage("Заповни назву і текст нотатки.", true);
    return;
  }

  try {
    if (editingId) {
      await requestJson(`/notes/${editingId}`, {
        method: "PATCH",
        body: JSON.stringify(payload),
      });
      showMessage("Зміни збережено.");
    } else {
      await requestJson("/notes", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      showMessage("Нотатку додано.");
    }

    resetForm();
    await loadNotes();
  } catch (error) {
    showMessage(error.message, true);
  }
});

cancelButton.addEventListener("click", () => {
  resetForm();
  showMessage("");
});

refreshButton.addEventListener("click", loadNotes);

loadNotes();
