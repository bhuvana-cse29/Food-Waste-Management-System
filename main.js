/**
 * FoodShare – Food Waste Management System
 * Main JavaScript File
 */

document.addEventListener("DOMContentLoaded", function () {
  // 1. Mobile Navigation Toggle
  const navToggle = document.getElementById("navToggle");
  const navMenu = document.getElementById("navMenu");

  if (navToggle && navMenu) {
    navToggle.addEventListener("click", function () {
      navMenu.classList.toggle("open");
    });
  }

  // 2. Auto-dismiss Flash Alerts
  const alerts = document.querySelectorAll(".alert");
  alerts.forEach(function (alert) {
    const closeBtn = alert.querySelector(".alert-close");
    if (closeBtn) {
      closeBtn.addEventListener("click", function () {
        alert.style.opacity = "0";
        setTimeout(() => alert.remove(), 250);
      });
    }

    // Auto dismiss after 6 seconds
    setTimeout(function () {
      if (alert && alert.parentNode) {
        alert.style.transition = "opacity 0.5s ease";
        alert.style.opacity = "0";
        setTimeout(() => alert.remove(), 500);
      }
    }, 6000);
  });

  // 3. Registration Form Password Match Validation
  const registerForm = document.getElementById("registerForm");
  if (registerForm) {
    const password = document.getElementById("password");
    const confirmPassword = document.getElementById("confirm_password");
    const passwordError = document.getElementById("passwordError");

    function validatePasswordMatch() {
      if (!confirmPassword.value) {
        if (passwordError) passwordError.textContent = "";
        return true;
      }
      if (password.value !== confirmPassword.value) {
        if (passwordError) {
          passwordError.textContent = "Passwords do not match.";
          passwordError.style.color = "#dc2626";
        }
        confirmPassword.setCustomValidity("Passwords do not match");
        return false;
      } else {
        if (passwordError) {
          passwordError.textContent = "Passwords match ✓";
          passwordError.style.color = "#059669";
        }
        confirmPassword.setCustomValidity("");
        return true;
      }
    }

    if (password && confirmPassword) {
      password.addEventListener("input", validatePasswordMatch);
      confirmPassword.addEventListener("input", validatePasswordMatch);
    }

    registerForm.addEventListener("submit", function (e) {
      if (!validatePasswordMatch()) {
        e.preventDefault();
      }
    });
  }

  // 4. Instant Live Search on Available Food (Find Food Page)
  const searchInput = document.getElementById("liveSearchInput");
  const typeFilter = document.getElementById("typeFilterSelect");
  const foodCards = document.querySelectorAll(".food-card");

  if (searchInput || typeFilter) {
    function filterFoodListings() {
      const query = (searchInput ? searchInput.value.toLowerCase().trim() : "");
      const selectedType = (typeFilter ? typeFilter.value.toLowerCase() : "");

      foodCards.forEach(function (card) {
        const title = card.getAttribute("data-food-name") || "";
        const location = card.getAttribute("data-location") || "";
        const type = card.getAttribute("data-food-type") || "";
        const notes = card.getAttribute("data-notes") || "";

        const matchesQuery = !query || 
          title.includes(query) || 
          location.includes(query) || 
          notes.includes(query);

        const matchesType = !selectedType || type.toLowerCase() === selectedType;

        if (matchesQuery && matchesType) {
          card.style.display = "flex";
        } else {
          card.style.display = "none";
        }
      });
    }

    if (searchInput) {
      searchInput.addEventListener("input", filterFoodListings);
    }
    if (typeFilter) {
      typeFilter.addEventListener("change", filterFoodListings);
    }
  }

  // 5. Expiry Date Minimum Constraint for Donation Form
  const expiryInput = document.getElementById("expiry_date");
  if (expiryInput) {
    // Set min datetime to current local time formatted as YYYY-MM-DDTHH:MM
    const now = new Date();
    now.setMinutes(now.getMinutes() - now.getTimezoneOffset());
    expiryInput.min = now.toISOString().slice(0, 16);
  }
});
