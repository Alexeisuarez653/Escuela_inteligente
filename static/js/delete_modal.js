function openDeleteModal(actionUrl, nombre) {
  const modal = document.getElementById("deleteModal");
  const form = document.getElementById("deleteForm");
  const text = document.getElementById("deleteModalText");

  if (!modal || !form) return;

  form.action = actionUrl;
  if (text) {
    text.textContent = `¿Seguro que deseas eliminar a ${nombre}?`;
  }

  modal.classList.add("is-open");
}

function closeDeleteModal() {
  const modal = document.getElementById("deleteModal");
  const form = document.getElementById("deleteForm");
  if (modal) modal.classList.remove("is-open");
  if (form) form.action = "";
}

function overlayClick(event) {
  const modal = document.getElementById("deleteModal");
  if (event.target === modal) {
    closeDeleteModal();
  }
}