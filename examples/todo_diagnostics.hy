"""A language-agnostic TODO diagnostic server example.

This demonstrates document synchronization, state effects, and diagnostics
without depending on any particular programming language parser.

Smoke check:

    uv run hy examples/todo_diagnostics.hy --smoke
"""

(require chyls.spec [defregistry on-notification])
(import json)
(import sys)
(import chyls.protocol [DIAGNOSTIC-SEVERITY-INFORMATION diagnostic publish-diagnostics range text-document-sync TEXT-DOCUMENT-SYNC-INCREMENTAL])
(import chyls.server [dispatch handlers-from-namespace make-server effect])
(import chyls.stdio [serve])
(import chyls.workspace [open-document change-document close-document get-document])

(defn todo-diagnostics [uri text]
  (setv out [])
  (for [[line-number line] (enumerate (.splitlines text))]
    (setv column (.find line "TODO"))
    (when (!= column -1)
      (.append
        out
        (diagnostic
          "TODO marker"
          (range line-number column line-number (+ column 4))
          :severity DIAGNOSTIC-SEVERITY-INFORMATION
          :source "todo-example"))))
  out)

(defn diagnostics-for-state [state uri]
  (setv doc (get-document state uri))
  (if doc
      (todo-diagnostics uri (get doc "text"))
      []))

(defn did-open [event]
  (setv state (open-document (get event "state") (get event "params")))
  (setv uri (get (get (get event "params") "textDocument") "uri"))
  (effect
    :state state
    :notifications [(publish-diagnostics uri (diagnostics-for-state state uri))]))

(defn did-change [event]
  (setv state (change-document (get event "state") (get event "params")))
  (setv uri (get (get (get event "params") "textDocument") "uri"))
  (effect
    :state state
    :notifications [(publish-diagnostics uri (diagnostics-for-state state uri))]))

(defn did-close [event]
  (setv uri (get (get (get event "params") "textDocument") "uri"))
  (setv state (close-document (get event "state") (get event "params")))
  (effect
    :state state
    :notifications [(publish-diagnostics uri [])]))

(defregistry REGISTRY
  (on-notification "textDocument/didOpen" did-open
    :capability {"textDocumentSync" (text-document-sync :change TEXT-DOCUMENT-SYNC-INCREMENTAL)})
  (on-notification "textDocument/didChange" did-change)
  (on-notification "textDocument/didClose" did-close))

(defn make-todo-server []
  (make-server
    "chyls-todo-diagnostics"
    "1.0.0"
    REGISTRY
    (handlers-from-namespace (globals) REGISTRY)))

(defn smoke []
  (setv result
    (dispatch
      (make-todo-server)
      [{"jsonrpc" "2.0" "id" 1 "method" "initialize" "params" {}}
       {"jsonrpc" "2.0"
        "method" "textDocument/didOpen"
        "params" {"textDocument" {"uri" "file:///example.txt"
                                   "languageId" "plaintext"
                                   "version" 1
                                   "text" "first\nTODO make this better\nlast"}}}]))
  (print (json.dumps (get result "messages") :indent 2)))

(defn main []
  (if (in "--smoke" sys.argv)
      (smoke)
      (serve (make-todo-server) sys.stdin.buffer sys.stdout.buffer)))

(when (= __name__ "__main__")
  (main))
