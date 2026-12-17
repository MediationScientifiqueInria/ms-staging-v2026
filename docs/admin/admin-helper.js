(function registerTerritorySelectAll() {
  if (!window.CMS) {
    return;
  }

  const TerritorySelectControl = ({ field, forID, value, onChange }) => {
    const toArray = (fieldValue) => fieldValue?.toJS
      ? fieldValue.toJS()
      : Array.isArray(fieldValue)
        ? [...fieldValue]
        : fieldValue
          ? [fieldValue]
          : [];
    const configuredOptions = toArray(field.get("options")).map((option) => {
      if (typeof option === "string") {
        return { label: option, value: option };
      }

      return option;
    });
    const optionValues = configuredOptions.map((option) => option.value);
    const selectedValues = toArray(value).filter((item) => optionValues.includes(item));
    const selectedSet = new Set(selectedValues);
    const allSelected =
      optionValues.length > 0 &&
      optionValues.every((territory) => selectedSet.has(territory));

    const toggleTerritory = (territory, checked) => {
      const nextSelection = new Set(selectedValues);

      if (checked) {
        nextSelection.add(territory);
      } else {
        nextSelection.delete(territory);
      }

      onChange(optionValues.filter((option) => nextSelection.has(option)));
    };

    return window.html`
      <div id=${forID} class="territory-checkboxes" role="group" aria-label="Centre / Territoire">
        <label class="territory-checkboxes__option territory-checkboxes__option--all">
          <input
            type="checkbox"
            checked=${allSelected}
            onChange=${(event) => onChange(event.target.checked ? optionValues : [])}
          />
          <span>Tout ajouter</span>
        </label>
        ${configuredOptions.map((option) => window.html`
          <label class="territory-checkboxes__option" key=${option.value}>
            <input
              type="checkbox"
              checked=${selectedSet.has(option.value)}
              onChange=${(event) => toggleTerritory(option.value, event.target.checked)}
            />
            <span>${option.label}</span>
          </label>
        `)}
      </div>
    `;
  };

  window.CMS.registerFieldType("territory-select", TerritorySelectControl);
})();
