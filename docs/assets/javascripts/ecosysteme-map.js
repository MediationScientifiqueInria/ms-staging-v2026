(function () {
  "use strict";

  var centrePositions = {
    bordeaux: { x: 28, y: 64.28 },
    grenoble: { x: 73.28, y: 60.67 },
    lille: { x: 54.7, y: 6.4 },
    lyon: { x: 67.09, y: 56 },
    nancy: { x: 76.48, y: 24.65 },
    paris: { x: 50.3, y: 25 },
    rennes: { x: 20, y: 32 },
    saclay: { x: 48, y: 27 },
    "sophia-antipolis": { x: 81.5, y: 75.8 },
    siege: { x: 47, y: 25 }
  };

  function slugFromHref(href) {
    var match = href.match(/(?:^|\/)centres\/([^/?#]+?)(?:\.md|\/)?(?:[?#].*)?$/);
    return match ? match[1] : "";
  }

  function parseCentre(link) {
    var text = link.textContent.trim();
    var cityNode = link.querySelector("strong");
    var city = cityNode ? cityNode.textContent.trim() : text.split("—")[0].trim();
    var regionMatch = text.match(/\(([^()]*)\)\s*$/);
    var region = regionMatch ? regionMatch[1] : "";
    var description = text.replace(/\s*\([^()]*\)\s*$/, "").replace(/^.*?\s+—\s+/, "");

    return {
      city: city,
      description: description,
      href: link.href,
      region: region,
      slug: slugFromHref(link.getAttribute("href") || "")
    };
  }

  function mapIllustration() {
    return '<img class="centres-map__france" src="../assets/images/france-regions.svg?v=20261215-5" alt="" aria-hidden="true">';
  }

  function makeButton(className, label) {
    var button = document.createElement("button");
    button.type = "button";
    button.className = className;
    button.setAttribute("aria-pressed", "false");
    button.setAttribute("aria-label", label);
    return button;
  }

  function initialiseCentreMap() {
    var content = document.querySelector(".ecosysteme-content .section-page--markdown");
    if (!content || content.hasAttribute("data-centres-map-ready")) return;

    var sourceLinks = Array.prototype.slice.call(content.querySelectorAll("a.location-link"));
    var centres = sourceLinks.map(parseCentre).filter(function (centre) {
      return centrePositions[centre.slug];
    });
    if (!centres.length) return;

    content.setAttribute("data-centres-map-ready", "true");

    var section = document.createElement("section");
    section.className = "centres-explorer";
    section.setAttribute("aria-label", "Carte interactive des centres Inria");

    var mapPanel = document.createElement("div");
    mapPanel.className = "centres-map";
    mapPanel.innerHTML = mapIllustration();

    var markers = document.createElement("div");
    markers.className = "centres-map__markers";
    markers.setAttribute("aria-label", "Centres sur la carte");

    var sidePanel = document.createElement("div");
    sidePanel.className = "centres-explorer__panel";

    var detail = document.createElement("div");
    detail.className = "centre-detail";
    detail.setAttribute("aria-live", "polite");
    detail.innerHTML = [
      '<p class="centre-detail__eyebrow">Centre sélectionné</p>',
      '<h4 class="centre-detail__title"></h4>',
      '<p class="centre-detail__region"></p>',
      '<p class="centre-detail__description"></p>',
      '<a class="site-button centre-detail__link" href="#">Découvrir ce centre</a>'
    ].join("");

    var directoryTitle = document.createElement("p");
    directoryTitle.className = "centres-directory__title";
    directoryTitle.textContent = "Tous les centres";

    var directory = document.createElement("div");
    directory.className = "centres-directory";
    directory.setAttribute("role", "list");

    var markerButtons = [];
    var listButtons = [];

    function selectCentre(index, shouldFocus) {
      var centre = centres[index];
      markerButtons.forEach(function (button, buttonIndex) {
        var selected = buttonIndex === index;
        button.classList.toggle("is-selected", selected);
        button.setAttribute("aria-pressed", selected ? "true" : "false");
      });
      listButtons.forEach(function (button, buttonIndex) {
        var selected = buttonIndex === index;
        button.classList.toggle("is-selected", selected);
        button.setAttribute("aria-pressed", selected ? "true" : "false");
      });

      detail.querySelector(".centre-detail__title").textContent = centre.city;
      detail.querySelector(".centre-detail__region").textContent = centre.region;
      detail.querySelector(".centre-detail__description").textContent = centre.description;
      detail.querySelector(".centre-detail__link").href = centre.href;

      if (shouldFocus) detail.querySelector(".centre-detail__title").scrollIntoView({ block: "nearest" });
    }

    centres.forEach(function (centre, index) {
      var position = centrePositions[centre.slug];
      var marker = makeButton("centres-map__marker centres-map__marker--" + centre.slug, "Sélectionner le centre de " + centre.city);
      marker.style.setProperty("--marker-x", position.x + "%");
      marker.style.setProperty("--marker-y", position.y + "%");
      marker.innerHTML = '<span class="centres-map__pin" aria-hidden="true"></span><span class="centres-map__label">' + centre.city + "</span>";
      marker.addEventListener("click", function () { selectCentre(index, true); });
      markerButtons.push(marker);
      markers.appendChild(marker);

      var item = document.createElement("div");
      item.setAttribute("role", "listitem");
      var listButton = makeButton("centres-directory__button", "Sélectionner le centre de " + centre.city);
      var name = document.createElement("span");
      name.className = "centres-directory__name";
      name.textContent = centre.city;
      var region = document.createElement("span");
      region.className = "centres-directory__region";
      region.textContent = centre.region;
      listButton.appendChild(name);
      listButton.appendChild(region);
      listButton.addEventListener("click", function () { selectCentre(index, false); });
      listButtons.push(listButton);
      item.appendChild(listButton);
      directory.appendChild(item);
    });

    mapPanel.appendChild(markers);
    sidePanel.appendChild(detail);
    // Annuaire temporairement masqué, mais conservé pour pouvoir le réactiver.
    // sidePanel.appendChild(directoryTitle);
    // sidePanel.appendChild(directory);
    section.appendChild(mapPanel);
    section.appendChild(sidePanel);

    var firstSource = sourceLinks[0].closest("p") || sourceLinks[0];
    firstSource.parentNode.insertBefore(section, firstSource);
    sourceLinks.forEach(function (link) {
      var sourceRow = link.closest("p");
      if (sourceRow) sourceRow.hidden = true;
    });

    selectCentre(0, false);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initialiseCentreMap);
  } else {
    initialiseCentreMap();
  }

  if (window.document$ && typeof window.document$.subscribe === "function") {
    window.document$.subscribe(initialiseCentreMap);
  }
})();
