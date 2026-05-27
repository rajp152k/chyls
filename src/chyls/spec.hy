"""Data model and Hy macros for chyls LSP registries.

The public constructors return ordinary Python dictionaries. Macros are only a
compact authoring layer over the same dictionaries; they do not hide runtime
registration side effects.
"""

(defn _handler-name [handler]
  "Return a stable registry name for a handler reference."
  (if (callable handler)
      (getattr handler "__name__")
      (str handler)))

(defn _non-empty-string [value field]
  (setv text (str value))
  (when (= text "")
    (raise (ValueError (.format "{} must not be empty" field))))
  text)

(defn _without-none [mapping]
  (setv out {})
  (for [[key value] (.items mapping)]
    (when (is-not value None)
      (setv (get out key) value)))
  out)

(defn make-feature [method handler [kind "request"] [options None] [capability None] [doc None]]
  "Build a normalized request/notification feature spec."
  (when (not (in kind ["request" "notification"]))
    (raise (ValueError (.format "feature kind must be 'request' or 'notification', got {!r}" kind))))
  (_without-none
    {"kind" kind
     "method" (_non-empty-string method "method")
     "handler" (_handler-name handler)
     "options" options
     "capability" capability
     "doc" doc}))

(defn request [method handler [options None] [capability None] [doc None]]
  "Describe an LSP request handler as data."
  (make-feature method handler "request" options capability doc))

(defn notification [method handler [options None] [capability None] [doc None]]
  "Describe an LSP notification handler as data."
  (make-feature method handler "notification" options capability doc))

(defn command [name handler [doc None]]
  "Describe a workspace/executeCommand handler as data."
  (_without-none
    {"kind" "command"
     "command" (_non-empty-string name "command")
     "handler" (_handler-name handler)
     "doc" doc}))

(defn registry [#* specs]
  "Return an immutable registry tuple from zero or more specs."
  (tuple specs))

(defmacro defregistry [name #* specs]
  "Define a registry value from inline feature specs."
  `(do
     (import chyls.spec)
     (setv ~name (chyls.spec.registry ~@specs))))

(defmacro on-request [method handler #* args]
  "Macro sugar for a request spec; stores the handler symbol as data."
  `(do
     (import chyls.spec)
     (chyls.spec.request ~method ~(str handler) ~@args)))

(defmacro on-notification [method handler #* args]
  "Macro sugar for a notification spec; stores the handler symbol as data."
  `(do
     (import chyls.spec)
     (chyls.spec.notification ~method ~(str handler) ~@args)))

(defmacro on-command [name handler #* args]
  "Macro sugar for a command spec; stores the handler symbol as data."
  `(do
     (import chyls.spec)
     (chyls.spec.command ~name ~(str handler) ~@args)))
