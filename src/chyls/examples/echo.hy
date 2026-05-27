"""Tiny chyls registry used by docs and tests."""

(require chyls.spec [defregistry on-request on-command])
(import chyls.server [effect])
(import chyls.jsonrpc [notification])

(defn hover [event]
  {"contents" {"kind" "markdown" "value" "Hello from chyls"}})

(defn ping [event]
  {"ok" True "args" (.get event "arguments" [])})

(defn remember [event]
  (setv state (dict (.get event "state" {})))
  (setv (get state "last") (.get event "params" {}))
  (effect
    :result {"remembered" True}
    :state state
    :notifications [(notification "chyls/remembered" {"state" state})]))

(defregistry REGISTRY
  (on-request "textDocument/hover" hover
    :capability {"hoverProvider" True})
  (on-request "chyls/remember" remember)
  (on-command "example.ping" ping
    :doc "Return a small health-check payload."))
