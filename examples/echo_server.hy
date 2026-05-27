"""A tiny generic chyls language server.

Run a smoke check:

    uv run hy examples/echo_server.hy --smoke

Run over stdio from an editor/client:

    uv run hy examples/echo_server.hy
"""

(require chyls.spec [defregistry on-request on-command])
(import json)
(import sys)
(import chyls.protocol [completion-options])
(import chyls.server [dispatch-message handlers-from-namespace make-server])
(import chyls.stdio [serve])

(defn echo-hover [event]
  {"contents" {"kind" "markdown"
                "value" "**chyls echo server**\n\nThis response was generated from a data-oriented Hy registry."}})

(defn echo-completion [event]
  {"isIncomplete" False
   "items" [{"label" "chyls" "kind" 14 "detail" "framework name"}
            {"label" "composable" "kind" 14 "detail" "design principle"}
            {"label" "hy" "kind" 14 "detail" "implementation language"}]})

(defn hello-command [event]
  {"message" "hello from chyls"
   "arguments" (.get event "arguments" [])})

(defregistry REGISTRY
  (on-request "textDocument/hover" echo-hover
    :capability {"hoverProvider" True}
    :doc "Return a constant markdown hover response.")
  (on-request "textDocument/completion" echo-completion
    :capability {"completionProvider" (completion-options :trigger-characters [" "])}
    :doc "Return a small static completion list.")
  (on-command "chyls.echo.hello" hello-command
    :doc "Return command arguments for smoke testing."))

(defn make-echo-server []
  (make-server
    "chyls-echo"
    "1.0.0"
    REGISTRY
    (handlers-from-namespace (globals) REGISTRY)))

(defn smoke []
  (setv server (make-echo-server))
  (setv initialized
    (dispatch-message server {"jsonrpc" "2.0" "id" 1 "method" "initialize" "params" {}}))
  (setv server (get initialized "server"))
  (setv hover
    (dispatch-message server {"jsonrpc" "2.0" "id" 2 "method" "textDocument/hover" "params" {}}))
  (setv command
    (dispatch-message
      server
      {"jsonrpc" "2.0"
       "id" 3
       "method" "workspace/executeCommand"
       "params" {"command" "chyls.echo.hello" "arguments" ["one" "two"]}}))
  (print
    (json.dumps
      {"initialize" (get initialized "messages")
       "hover" (get hover "messages")
       "command" (get command "messages")}
      :indent 2)))

(defn main []
  (if (in "--smoke" sys.argv)
      (smoke)
      (serve (make-echo-server) sys.stdin.buffer sys.stdout.buffer)))

(when (= __name__ "__main__")
  (main))
