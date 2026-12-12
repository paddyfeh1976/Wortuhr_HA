class WortuhrMessageCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._hass = undefined;
    this._config = undefined;
  }

  setConfig(config) {
    if (!config.entity) {
      throw new Error("Bitte die kombinierte Wortuhr-Schaltfläche auswählen.");
    }
    this._config = config;
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
  }

  get hass() {
    return this._hass;
  }

  getCardSize() {
    return 1;
  }

  _render() {
    const title = document.createElement("div");
    title.className = "title";
    title.textContent = this._config.name || "Wortuhr senden";

    this.shadowRoot.innerHTML = `
      <style>
        :host {
          display: block;
        }
        .card {
          padding: 16px;
          border-radius: var(--ha-card-border-radius, 12px);
          background: var(--ha-card-background, var(--card-background-color, white));
          box-shadow: var(--ha-card-box-shadow, 0 2px 6px rgba(0, 0, 0, 0.15));
          color: var(--primary-text-color);
          font-family: var(--paper-font-body1_-_font-family, sans-serif);
        }
        .title {
          margin-bottom: 12px;
          font-size: 1.1em;
          font-weight: 500;
        }
        button {
          min-height: 40px;
          border: 0;
          border-radius: 6px;
          padding: 8px 16px;
          background: var(--primary-color);
          color: var(--text-primary-color, white);
          font: inherit;
          cursor: pointer;
        }
        button:disabled {
          opacity: 0.6;
          cursor: wait;
        }
        dialog {
          width: min(440px, calc(100vw - 48px));
          max-height: calc(100vh - 48px);
          overflow: auto;
          border: 0;
          border-radius: var(--ha-dialog-border-radius, 12px);
          padding: 24px;
          background: var(--card-background-color, white);
          color: var(--primary-text-color);
          box-shadow: 0 8px 28px rgba(0, 0, 0, 0.3);
          font: inherit;
        }
        dialog::backdrop {
          background: rgba(0, 0, 0, 0.45);
        }
        h2 {
          margin: 0 0 20px;
          font-size: 1.25em;
        }
        label {
          display: block;
          margin: 14px 0 6px;
          font-size: 0.9em;
        }
        textarea,
        select {
          box-sizing: border-box;
          width: 100%;
          border: 1px solid var(--divider-color);
          border-radius: 4px;
          padding: 10px;
          background: var(--card-background-color, white);
          color: var(--primary-text-color);
          font: inherit;
        }
        textarea {
          min-height: 84px;
          resize: vertical;
        }
        .actions {
          display: flex;
          justify-content: flex-end;
          gap: 8px;
          margin-top: 24px;
        }
        .secondary {
          background: transparent;
          color: var(--primary-color);
        }
        .error {
          margin-top: 12px;
          color: var(--error-color, #b3261e);
        }
      </style>
      <ha-card class="card">
        <div class="title"></div>
        <button id="open" type="button">Nachricht oder Event senden</button>
        <div id="card-error" class="error" role="alert"></div>
      </ha-card>
      <dialog id="dialog" aria-labelledby="dialog-title">
        <form id="form">
          <h2 id="dialog-title">Nachricht oder Event senden</h2>
          <label for="message">Text</label>
          <textarea id="message" required></textarea>
          <label for="color">Nachrichtenfarbe</label>
          <select id="color"></select>
          <label for="pre-animation">Voranimation</label>
          <select id="pre-animation"></select>
          <label for="post-animation">Nachanimation</label>
          <select id="post-animation"></select>
          <div id="dialog-error" class="error" role="alert"></div>
          <div class="actions">
            <button id="cancel" class="secondary" type="button">Abbrechen</button>
            <button id="submit" type="submit">OK</button>
          </div>
        </form>
      </dialog>
    `;

    this.shadowRoot.querySelector(".title").textContent =
      this._config.name || "Wortuhr senden";
    this.shadowRoot.getElementById("open").addEventListener("click", () => {
      this._openDialog();
    });
    this.shadowRoot.getElementById("cancel").addEventListener("click", () => {
      this.shadowRoot.getElementById("dialog").close();
    });
    this.shadowRoot.getElementById("form").addEventListener("submit", (event) => {
      event.preventDefault();
      this._submit();
    });
  }

  _getInputEntities() {
    if (!this._hass) {
      throw new Error("Home Assistant ist noch nicht bereit.");
    }
    const button = this._hass.states[this._config.entity];
    const attributes = button?.attributes;
    const entities = {
      message: attributes?.message_text_entity_id,
      color: attributes?.message_color_entity_id,
      preAnimation: attributes?.pre_animation_entity_id,
      postAnimation: attributes?.post_animation_entity_id,
    };

    for (const [field, entityId] of Object.entries(entities)) {
      if (!entityId || !this._hass.states[entityId]) {
        throw new Error(`Die Eingabe für „${field}“ ist nicht verfügbar.`);
      }
    }
    return entities;
  }

  _populateSelect(selectId, entityId, noAnimation = false) {
    const entityState = this._hass.states[entityId];
    const options = entityState.attributes.options;
    if (!Array.isArray(options)) {
      throw new Error("Die Optionen einer Eingabe konnten nicht geladen werden.");
    }

    const select = this.shadowRoot.getElementById(selectId);
    select.replaceChildren();
    for (const value of options) {
      const option = document.createElement("option");
      option.value = value;
      option.textContent = noAnimation && !value.trim() ? "Keine" : value;
      select.append(option);
    }
    select.value = entityState.state;
  }

  _openDialog() {
    const cardError = this.shadowRoot.getElementById("card-error");
    cardError.textContent = "";
    try {
      const entities = this._getInputEntities();
      const message = this._hass.states[entities.message];
      this.shadowRoot.getElementById("message").value =
        message.state === "unknown" ? "" : message.state;
      this._populateSelect("color", entities.color);
      this._populateSelect("pre-animation", entities.preAnimation, true);
      this._populateSelect("post-animation", entities.postAnimation, true);
      this.shadowRoot.getElementById("dialog-error").textContent = "";
      this.shadowRoot.getElementById("dialog").showModal();
    } catch (error) {
      cardError.textContent = error.message || "Die Eingaben konnten nicht geladen werden.";
    }
  }

  async _submit() {
    const submit = this.shadowRoot.getElementById("submit");
    const errorElement = this.shadowRoot.getElementById("dialog-error");
    submit.disabled = true;
    errorElement.textContent = "";
    try {
      const entities = this._getInputEntities();
      await this._hass.callService("text", "set_value", {
        entity_id: entities.message,
        value: this.shadowRoot.getElementById("message").value,
      });
      await this._hass.callService("select", "select_option", {
        entity_id: entities.color,
        option: this.shadowRoot.getElementById("color").value,
      });
      await this._hass.callService("select", "select_option", {
        entity_id: entities.preAnimation,
        option: this.shadowRoot.getElementById("pre-animation").value,
      });
      await this._hass.callService("select", "select_option", {
        entity_id: entities.postAnimation,
        option: this.shadowRoot.getElementById("post-animation").value,
      });
      await this._hass.callService("button", "press", {
        entity_id: this._config.entity,
      });
      this.shadowRoot.getElementById("dialog").close();
    } catch (error) {
      errorElement.textContent =
        error.message || "Die Nachricht konnte nicht gesendet werden.";
    } finally {
      submit.disabled = false;
    }
  }
}

if (!customElements.get("wortuhr-message-card")) {
  customElements.define("wortuhr-message-card", WortuhrMessageCard);
}

window.customCards = window.customCards || [];
if (!window.customCards.some((card) => card.type === "wortuhr-message-card")) {
  window.customCards.push({
    type: "wortuhr-message-card",
    name: "Wortuhr Nachricht/Event",
    description: "Öffnet einen Dialog zum Senden einer Nachricht oder eines Events.",
  });
}
