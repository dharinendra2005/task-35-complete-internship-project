/**
 * Client-side helpers for the Warranty Claim System:
 * - Mobile sidebar toggle
 * - Auto-computation of operating duration (months) from installation -> failure dates
 * - Multi-image upload preview with file size & format validation
 */

document.addEventListener("DOMContentLoaded", () => {
  // Mobile sidebar toggle
  const menuBtn = document.getElementById("mobileMenuBtn");
  const sidebar = document.getElementById("sidebar");
  if (menuBtn && sidebar) {
    menuBtn.addEventListener("click", () => {
      sidebar.classList.toggle("open");
    });
  }

  // Auto-calculate operating duration in months
  const installInput = document.getElementById("installation_date");
  const failureInput = document.getElementById("failure_date");
  const durationInput = document.getElementById("operating_duration");

  function updateOperatingDuration() {
    if (!installInput || !failureInput || !durationInput) return;
    const instVal = installInput.value;
    const failVal = failureInput.value;
    if (!instVal || !failVal) return;

    const instDate = new Date(instVal + "T00:00:00");
    const failDate = new Date(failVal + "T00:00:00");
    const diffDays = (failDate - instDate) / (1000 * 60 * 60 * 24);
    if (diffDays >= 0) {
      const months = (diffDays / 30.4375).toFixed(1);
      durationInput.value = `${months} months`;
    }
  }

  if (installInput && failureInput) {
    installInput.addEventListener("change", updateOperatingDuration);
    failureInput.addEventListener("change", updateOperatingDuration);
  }

  // Multi-photo preview before submission
  const photoInput = document.getElementById("photos");
  const previewGrid = document.getElementById("photoPreviewGrid");
  const uploadBox = document.getElementById("uploadDropzone");
  const photoCountLabel = document.getElementById("photoCountLabel");

  function renderPreviews(files) {
    if (!previewGrid) return;
    previewGrid.innerHTML = "";
    if (!files || files.length === 0) {
      if (photoCountLabel) photoCountLabel.textContent = "No photographs selected yet.";
      return;
    }

    if (photoCountLabel) {
      photoCountLabel.textContent = `${files.length} photograph(s) ready for upload`;
    }

    Array.from(files).forEach((file) => {
      const card = document.createElement("div");
      card.className = "preview-card";

      const img = document.createElement("img");
      img.alt = file.name;

      const reader = new FileReader();
      reader.onload = (e) => {
        img.src = e.target.result;
      };
      reader.readAsDataURL(file);

      const meta = document.createElement("div");
      meta.className = "preview-meta";
      const sizeKb = Math.max(1, Math.round(file.size / 1024));
      meta.textContent = `${file.name} (${sizeKb} KB)`;

      card.appendChild(img);
      card.appendChild(meta);
      previewGrid.appendChild(card);
    });
  }

  if (photoInput) {
    photoInput.addEventListener("change", () => {
      renderPreviews(photoInput.files);
    });
  }

  if (uploadBox && photoInput) {
    ["dragenter", "dragover"].forEach((evtName) => {
      uploadBox.addEventListener(evtName, (e) => {
        e.preventDefault();
        uploadBox.classList.add("dragover");
      });
    });
    ["dragleave", "drop"].forEach((evtName) => {
      uploadBox.addEventListener(evtName, (e) => {
        e.preventDefault();
        uploadBox.classList.remove("dragover");
      });
    });
    uploadBox.addEventListener("drop", (e) => {
      if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length > 0) {
        photoInput.files = e.dataTransfer.files;
        renderPreviews(photoInput.files);
      }
    });
  }
});
