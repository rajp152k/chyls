"""Generic immutable-ish workspace/document state helpers.

The helpers here are deliberately framework-level and language-agnostic. They
store LSP text documents as plain dictionaries under the `documents` state key and
return replacement state maps instead of mutating the caller's state in place.
"""

(defn _documents [state]
  (dict (.get (or state {}) "documents" {})))

(defn with-document [state document]
  "Return state with `document` stored by URI."
  (setv next-state (dict (or state {})))
  (setv docs (_documents state))
  (setv (get docs (get document "uri")) document)
  (setv (get next-state "documents") docs)
  next-state)

(defn without-document [state uri]
  "Return state with a URI removed from the document table."
  (setv next-state (dict (or state {})))
  (setv docs (_documents state))
  (when (in uri docs)
    (del (get docs uri)))
  (setv (get next-state "documents") docs)
  next-state)

(defn get-document [state uri [default None]]
  "Look up a document map from workspace state."
  (.get (.get (or state {}) "documents" {}) uri default))

(defn document [uri text [language-id None] [version None]]
  "Build a generic text document map."
  (setv out {"uri" uri "text" text})
  (when (is-not language-id None)
    (setv (get out "languageId") language-id))
  (when (is-not version None)
    (setv (get out "version") version))
  out)

(defn open-document [state params]
  "Apply textDocument/didOpen params to state."
  (setv text-document (get params "textDocument"))
  (with-document
    state
    (document
      (get text-document "uri")
      (get text-document "text")
      (.get text-document "languageId")
      (.get text-document "version"))))

(defn close-document [state params]
  "Apply textDocument/didClose params to state."
  (without-document state (get (get params "textDocument") "uri")))

(defn position-to-offset [text position]
  "Convert a line/character position to a Python string offset.

This helper uses Python string indices. Servers that negotiate UTF-16 or UTF-8
position encodings can replace it with an encoding-aware adapter at the edge.
  "
  (setv target-line (max 0 (int (.get position "line" 0))))
  (setv target-char (max 0 (int (.get position "character" 0))))
  (setv offset 0)
  (setv lines (.splitlines text True))
  (for [[index line-text] (enumerate lines)]
    (if (< index target-line)
        (setv offset (+ offset (len line-text)))
        (return (min (+ offset target-char) (len text)))))
  (min (+ offset target-char) (len text)))

(defn offset-to-position [text offset]
  "Convert a Python string offset to an LSP-like position map."
  (setv safe-offset (min (max 0 (int offset)) (len text)))
  (setv line 0)
  (setv character 0)
  (for [ch (cut text 0 safe-offset)]
    (if (= ch "\n")
        (do
          (setv line (+ line 1))
          (setv character 0))
        (setv character (+ character 1))))
  {"line" line "character" character})

(defn apply-text-change [text change]
  "Apply one LSP content change to text.

Full-document changes are represented by a change with no `range`; incremental
changes use `range.start` and `range.end` positions.
  "
  (when (not (in "range" change))
    (return (get change "text")))
  (setv change-range (get change "range"))
  (setv start (position-to-offset text (get change-range "start")))
  (setv end (position-to-offset text (get change-range "end")))
  (+ (cut text 0 start) (get change "text") (cut text end None)))

(defn apply-text-changes [text changes]
  "Apply a sequence of content changes in order."
  (setv out text)
  (for [change changes]
    (setv out (apply-text-change out change)))
  out)

(defn change-document [state params]
  "Apply textDocument/didChange params to state."
  (setv text-document (get params "textDocument"))
  (setv uri (get text-document "uri"))
  (setv current (get-document state uri))
  (when (is current None)
    (raise (KeyError (.format "document is not open: {}" uri))))
  (setv next-document (dict current))
  (setv (get next-document "text") (apply-text-changes (get current "text") (get params "contentChanges")))
  (when (in "version" text-document)
    (setv (get next-document "version") (get text-document "version")))
  (with-document state next-document))
