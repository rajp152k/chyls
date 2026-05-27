(require chyls.spec [defregistry on-request on-notification on-command])
(import chyls.protocol [completion-options])

(defn hover [event]
  {"contents" "hi"})

(defn did-open [event]
  None)

(defn ping [event]
  {"args" (.get event "arguments" [])})

(defregistry REGISTRY
  (on-request "textDocument/hover" hover
    :capability {"hoverProvider" True})
  (on-request "textDocument/completion" hover
    :capability {"completionProvider" (completion-options :trigger-characters ["."])})
  (on-notification "textDocument/didOpen" did-open)
  (on-command "example.ping" ping))
