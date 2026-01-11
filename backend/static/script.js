document.addEventListener("DOMContentLoaded", function () {
  // Functie om de status van de navigatielink in te stellen
  window.setActive = function (event) {
    // Verwijder 'active' class van alle links
    const links = document.querySelectorAll(".navbar-menu a");
    links.forEach((link) => link.classList.remove("active"));
    // Voeg 'active' class toe aan de geklikte link
    event.currentTarget.classList.add("active");
  };

  // Functie om naar de bovenkant van de pagina te scrollen
  window.scrollToTop = function () {
    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  };

  // Functie om naar de device tabel te scrollen
  window.scrollToDevices = function (event) {
    event.preventDefault();
    document.querySelector("#devices").scrollIntoView({
      behavior: "smooth",
    });
  };

  // Functie om de kaart te tonen/verbergen
  const mapToggleBtn = document.querySelector(".map-toggle-btn");
  const mapContent = document.querySelector(".map-content");
  if (mapToggleBtn && mapContent) {
    mapToggleBtn.addEventListener("click", () => {
      mapToggleBtn.classList.toggle("collapsed");
      mapContent.classList.toggle("collapsed");
      const icon = mapToggleBtn.querySelector("i");
      if (mapToggleBtn.classList.contains("collapsed")) {
        icon.classList.remove("fa-chevron-up");
        icon.classList.add("fa-chevron-down");
      } else {
        icon.classList.remove("fa-chevron-down");
        icon.classList.add("fa-chevron-up");
      }
    });
  }

  // Observer voor animaties bij het scrollen
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.style.animationPlayState = "running";
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.1 }
  );

  // Voeg animatie toe aan elementen die in beeld komen
  const animatedElements = document.querySelectorAll(
    ".stat-card, .chart-panel, .devices-panel, .filter-panel, .map-panel"
  );
  animatedElements.forEach((el) => {
    el.style.animation = `fadeInUp 0.6s ease-out forwards`;
    el.style.animationPlayState = "paused";
    observer.observe(el);
  });

  // Keyframes voor de animatie toevoegen aan de stylesheet
  const styleSheet = document.styleSheets[0];
  styleSheet.insertRule(
    `@keyframes fadeInUp {
      from {
        opacity: 0;
        transform: translateY(30px);
      }
      to {
        opacity: 1;
        transform: translateY(0);
      }
    }`,
    styleSheet.cssRules.length
  );

  // Update de RSSI-waarde weergave
  const rssiSlider = document.getElementById("rssi-range");
  const rssiValue = document.getElementById("rssi-value-display");
  if (rssiSlider && rssiValue) {
    rssiSlider.addEventListener("input", (event) => {
      rssiValue.textContent = `${event.target.value} dBm`;
    });
  }

  // Subtiele 3D-hover voor de hero
  const hero = document.querySelector("header");
  if (hero) {
    hero.addEventListener("mousemove", (event) => {
      const rect = hero.getBoundingClientRect();
      const x = (event.clientX - rect.left) / rect.width - 0.5;
      const y = (event.clientY - rect.top) / rect.height - 0.5;

      const rotateX = y * -4; // beweeg omgekeerd met muis
      const rotateY = x * 4;

      hero.style.transform = `perspective(900px) rotateX(${rotateX}deg) rotateY(${rotateY}deg)`;
    });

    hero.addEventListener("mouseleave", () => {
      hero.style.transform = "perspective(900px) rotateX(0deg) rotateY(0deg)";
    });
  }
});
