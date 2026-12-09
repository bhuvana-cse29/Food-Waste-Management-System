/**
 * FoodShare – Dashboard JavaScript
 * Handlers for modals, tabs, and action confirmations
 */

document.addEventListener("DOMContentLoaded", function () {
  // Modal handling for Quick Add Donation
  const openModalBtn = document.getElementById("openDonationModalBtn");
  const closeModalBtn = document.getElementById("closeDonationModalBtn");
  const modalOverlay = document.getElementById("donationModalOverlay");

  if (openModalBtn && modalOverlay) {
    openModalBtn.addEventListener("click", function () {
      modalOverlay.classList.add("open");
    });
  }

  if (closeModalBtn && modalOverlay) {
    closeModalBtn.addEventListener("click", function () {
      modalOverlay.classList.remove("open");
    });

    modalOverlay.addEventListener("click", function (e) {
      if (e.target === modalOverlay) {
        modalOverlay.classList.remove("open");
      }
    });
  }

  // Confirm delete for donation removal
  const deleteForms = document.querySelectorAll(".delete-donation-form");
  deleteForms.forEach(function (form) {
    form.addEventListener("submit", function (e) {
      const foodName = form.getAttribute("data-food-name") || "this donation";
      const confirmed = confirm(`Are you sure you want to delete "${foodName}"? This action cannot be undone.`);
      if (!confirmed) {
        e.preventDefault();
      }
    });
  });

  // Tab switching if tabs are present
  const tabButtons = document.querySelectorAll(".dashboard-tab-btn");
  const tabContents = document.querySelectorAll(".dashboard-tab-content");

  tabButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      const targetTab = btn.getAttribute("data-target");

      tabButtons.forEach(b => b.classList.remove("active"));
      tabContents.forEach(c => c.style.display = "none");

      btn.classList.add("active");
      const activeContent = document.getElementById(targetTab);
      if (activeContent) {
        activeContent.style.display = "block";
      }
    });
  });
});
