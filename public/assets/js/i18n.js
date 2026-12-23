/* Better Duero - language switching. Adapted from Better Solano (MIT, Ramon Logan Jr.).
   The strings live in i18n/*.json and are packed into translations.js by the build (src/lib/i18n.ts).
   A string that is missing in Filipino or Cebuano falls back to English. */

const TranslationEngine = {
  currentLang: 'en',
  defaultLang: 'en',
  supportedLangs: ['en', 'fil', 'ceb'],
  langNames: {
    en: 'English',
    fil: 'Filipino',
    ceb: 'Cebuano',
  },
  langCodes: {
    en: 'en',
    fil: 'fil',
    ceb: 'ceb',
  },
  initialized: false,
  observers: [],

  /**
   * Initialize the translation engine
   */
  init: function () {
    if (this.initialized) return;

    // Try to get saved language, then browser preference
    let savedLang = this.readStoredLang();
    if (!savedLang || !this.supportedLangs.includes(savedLang)) {
      savedLang = this.detectBrowserLanguage();
    }

    this.currentLang = savedLang;
    this.applyTranslations(this.currentLang);
    this.updateActiveButton(this.currentLang);
    this.setupEventListeners();
    this.setupMutationObserver();
    this.initialized = true;
  },

  /**
   * Read the saved language preference.
   *
   * Touching localStorage at all — even `typeof localStorage` — throws in
   * Safari private browsing and wherever site data is blocked. Because init()
   * ran before anything else on the page, that exception took the whole
   * translation engine down with it and left the page untranslated.
   *
   * @returns {string|null} Saved language code, or null when unavailable
   */
  readStoredLang: function () {
    try {
      return localStorage.getItem('selectedLang');
    } catch (e) {
      return null;
    }
  },

  /**
   * Persist the language preference, tolerating blocked or full storage.
   * @param {string} lang - Language code to save
   */
  storeLang: function (lang) {
    try {
      localStorage.setItem('selectedLang', lang);
    } catch (e) {
      // Preference will not survive the session, but the switch still applies.
    }
  },

  /**
   * Detect browser language preference
   */
  detectBrowserLanguage: function () {
    const browserLang = navigator.language || navigator.userLanguage;
    const langCode = browserLang.split('-')[0].toLowerCase();

    // Map common codes
    if (langCode === 'tl' || langCode === 'fil') return 'fil';
    // 'bis' is an older tag some devices still send for Bisaya.
    if (langCode === 'ceb' || langCode === 'bis') return 'ceb';
    if (langCode === 'en') return 'en';

    return this.defaultLang;
  },

  /**
   * Get translation with fallback support
   */
  getTranslation: function (key, lang, params) {
    lang = lang || this.currentLang;
    let translation = null;

    // Try current language
    if (translations[lang] && translations[lang][key]) {
      translation = translations[lang][key];
    }
    // Fallback to default language
    else if (translations[this.defaultLang] && translations[this.defaultLang][key]) {
      translation = translations[this.defaultLang][key];
    }

    // Apply parameters if provided
    if (translation && params) {
      translation = this.interpolate(translation, params);
    }

    return translation;
  },

  /**
   * Interpolate parameters into translation string
   * Usage: getTranslation('greeting', 'en', { name: 'Juan' })
   * Translation: "Hello, {{name}}!" -> "Hello, Juan!"
   */
  interpolate: function (text, params) {
    return text.replace(/\{\{(\w+)\}\}/g, function (match, key) {
      return params.hasOwnProperty(key) ? params[key] : match;
    });
  },

  /**
   * Get plural form of translation
   * Usage: getPlural('items', 5, 'en')
   */
  getPlural: function (key, count, lang) {
    lang = lang || this.currentLang;
    const singularKey = key;
    const pluralKey = key + '_plural';

    if (count === 1) {
      return this.getTranslation(singularKey, lang, { count: count });
    }

    // Try plural form first
    let translation = this.getTranslation(pluralKey, lang, { count: count });
    if (!translation) {
      translation = this.getTranslation(singularKey, lang, { count: count });
    }

    return translation;
  },

  /**
   * Translate a specific element
   */
  translateElement: function (element, lang) {
    lang = lang || this.currentLang;

    // Text content
    const i18nKey = element.getAttribute('data-i18n');
    if (i18nKey) {
      const translation = this.getTranslation(i18nKey, lang);
      if (translation) {
        if (element.tagName === 'INPUT' || element.tagName === 'TEXTAREA') {
          if (element.type === 'submit' || element.type === 'button') {
            element.value = translation;
          }
        } else {
          element.textContent = translation;
        }
      }
    }

    // Placeholder
    const placeholderKey = element.getAttribute('data-i18n-placeholder');
    if (placeholderKey) {
      const translation = this.getTranslation(placeholderKey, lang);
      if (translation) element.placeholder = translation;
    }

    // Title attribute
    const titleKey = element.getAttribute('data-i18n-title');
    if (titleKey) {
      const translation = this.getTranslation(titleKey, lang);
      if (translation) element.title = translation;
    }

    // Aria-label
    const ariaKey = element.getAttribute('data-i18n-aria');
    if (ariaKey) {
      const translation = this.getTranslation(ariaKey, lang);
      if (translation) element.setAttribute('aria-label', translation);
    }

    // Alt text for images
    const altKey = element.getAttribute('data-i18n-alt');
    if (altKey) {
      const translation = this.getTranslation(altKey, lang);
      if (translation) element.alt = translation;
    }
  },

  /**
   * Apply translations to all elements
   */
  applyTranslations: function (lang) {
    if (!translations[lang]) {
      console.warn('[TranslationEngine] Language not found:', lang, '- using default');
      lang = this.defaultLang;
    }

    const self = this;

    // Translate all data-i18n elements
    document.querySelectorAll('[data-i18n]').forEach(function (el) {
      self.translateElement(el, lang);
    });

    // Translate placeholders
    document.querySelectorAll('[data-i18n-placeholder]').forEach(function (el) {
      self.translateElement(el, lang);
    });

    // Translate titles
    document.querySelectorAll('[data-i18n-title]').forEach(function (el) {
      self.translateElement(el, lang);
    });

    // Translate aria-labels
    document.querySelectorAll('[data-i18n-aria]').forEach(function (el) {
      self.translateElement(el, lang);
    });

    // Translate alt texts
    document.querySelectorAll('[data-i18n-alt]').forEach(function (el) {
      self.translateElement(el, lang);
    });

    // Page title: "<translated title> | Better Duero"
    const titleKey = document.documentElement.getAttribute('data-title');
    const pageTitle = titleKey && this.getTranslation(titleKey, lang);
    if (pageTitle) {
      document.title = pageTitle.includes('Better Duero')
        ? pageTitle
        : pageTitle + ' | Better Duero';
    }

    // Update document language attribute
    document.documentElement.lang = this.langCodes[lang] || lang;

    // Save preference
    this.currentLang = lang;
    this.storeLang(lang);

    // Dispatch event for other scripts
    document.dispatchEvent(
      new CustomEvent('languageChanged', {
        detail: {
          language: lang,
          langCode: this.langCodes[lang],
          langName: this.langNames[lang],
        },
      })
    );

    // Notify observers
    this.notifyObservers(lang);
  },

  /**
   * Update active state on language buttons
   */
  updateActiveButton: function (lang) {
    document.querySelectorAll('.lang-btn').forEach(function (btn) {
      const isActive = btn.dataset.lang === lang;
      btn.classList.toggle('active', isActive);
      btn.setAttribute('aria-pressed', isActive ? 'true' : 'false');
      btn.setAttribute('aria-current', isActive ? 'true' : 'false');
    });
  },

  /**
   * Setup event listeners for language buttons
   */
  setupEventListeners: function () {
    const self = this;

    document.querySelectorAll('.lang-btn').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        const lang = this.dataset.lang;
        if (self.supportedLangs.includes(lang)) {
          self.switchLanguage(lang);
        }
      });
    });

    // Also handle select dropdowns
    document.querySelectorAll('.lang-select').forEach(function (select) {
      select.addEventListener('change', function (e) {
        const lang = this.value;
        if (self.supportedLangs.includes(lang)) {
          self.switchLanguage(lang);
        }
      });
    });
  },

  /**
   * Setup mutation observer for dynamically added content
   */
  setupMutationObserver: function () {
    const self = this;

    const observer = new MutationObserver(function (mutations) {
      mutations.forEach(function (mutation) {
        mutation.addedNodes.forEach(function (node) {
          if (node.nodeType === Node.ELEMENT_NODE) {
            // Translate the new element if it has i18n attributes
            if (
              node.hasAttribute &&
              (node.hasAttribute('data-i18n') ||
                node.hasAttribute('data-i18n-placeholder') ||
                node.hasAttribute('data-i18n-title') ||
                node.hasAttribute('data-i18n-aria') ||
                node.hasAttribute('data-i18n-alt'))
            ) {
              self.translateElement(node, self.currentLang);
            }

            // Also check children
            if (node.querySelectorAll) {
              node
                .querySelectorAll(
                  '[data-i18n], [data-i18n-placeholder], [data-i18n-title], [data-i18n-aria], [data-i18n-alt]'
                )
                .forEach(function (el) {
                  self.translateElement(el, self.currentLang);
                });
            }
          }
        });
      });
    });

    observer.observe(document.body, {
      childList: true,
      subtree: true,
    });
  },

  /**
   * Switch to a different language
   */
  switchLanguage: function (lang) {
    if (!this.supportedLangs.includes(lang)) {
      console.warn('[TranslationEngine] Unsupported language:', lang);
      return false;
    }

    this.applyTranslations(lang);
    this.updateActiveButton(lang);
    return true;
  },

  /**
   * Get current language
   */
  getCurrentLanguage: function () {
    return this.currentLang;
  },

  /**
   * Get language name
   */
  getLanguageName: function (lang) {
    return this.langNames[lang || this.currentLang] || lang;
  },

  /**
   * Get all supported languages
   */
  getSupportedLanguages: function () {
    return this.supportedLangs.map(function (lang) {
      return {
        code: lang,
        name: this.langNames[lang],
        htmlCode: this.langCodes[lang],
      };
    }, this);
  },

  /**
   * Add observer for language changes
   */
  addObserver: function (callback) {
    if (typeof callback === 'function') {
      this.observers.push(callback);
    }
  },

  /**
   * Remove observer
   */
  removeObserver: function (callback) {
    const index = this.observers.indexOf(callback);
    if (index > -1) {
      this.observers.splice(index, 1);
    }
  },

  /**
   * Notify all observers of language change
   */
  notifyObservers: function (lang) {
    this.observers.forEach(function (callback) {
      try {
        callback(lang);
      } catch (e) {
        console.error('[TranslationEngine] Observer error:', e);
      }
    });
  },

  /**
   * Translate text directly (for dynamic content)
   */
  t: function (key, params) {
    return this.getTranslation(key, this.currentLang, params) || key;
  },

  /**
   * Check if a translation key exists
   */
  hasTranslation: function (key, lang) {
    lang = lang || this.currentLang;
    return !!(translations[lang] && translations[lang][key]);
  },
};

// Initialize when DOM is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', function () {
    TranslationEngine.init();
  });
} else {
  TranslationEngine.init();
}

// Export for module systems
if (typeof module !== 'undefined' && module.exports) {
  module.exports = { TranslationEngine, translations };
}

// Global access
if (typeof window !== 'undefined') {
  window.TranslationEngine = TranslationEngine;
  window.t = function (key, params) {
    return TranslationEngine.t(key, params);
  };
}
