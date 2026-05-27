"""LSP stdio framing helpers.

These helpers deliberately operate on parsed message dictionaries or bytes. The
server runtime remains separate from transport so tests and alternate transports
can reuse the same dispatch data.
"""

(import json)

(defn encode-message [message]
  "Encode a JSON-RPC message as an LSP Content-Length frame."
  (setv payload (.encode (json.dumps message :separators ["," ":"]) "utf-8"))
  (setv header (.encode (.format "Content-Length: {}\r\n\r\n" (len payload)) "ascii"))
  (+ header payload))

(defn decode-frame [frame]
  "Decode one complete LSP Content-Length frame into a message dictionary."
  (setv separator b"\r\n\r\n")
  (setv header-end (.find frame separator))
  (when (= header-end -1)
    (raise (ValueError "missing LSP header separator")))
  (setv header (.decode (cut frame 0 header-end) "ascii"))
  (setv content-length None)
  (for [line (.split header "\r\n")]
    (setv [key value] (.split line ":" 1))
    (when (= (.lower (.strip key)) "content-length")
      (setv content-length (int (.strip value)))))
  (when (is content-length None)
    (raise (ValueError "missing Content-Length header")))
  (setv body-start (+ header-end (len separator)))
  (setv body (cut frame body-start (+ body-start content-length)))
  (when (!= (len body) content-length)
    (raise (ValueError "incomplete LSP frame body")))
  (json.loads (.decode body "utf-8")))

(defn read-message [stream]
  "Read one Content-Length-framed JSON-RPC message from a binary stream."
  (setv headers [])
  (while True
    (setv line (.readline stream))
    (when (= line b"")
      (return None))
    (when (in line [b"\r\n" b"\n"])
      (break))
    (.append headers (.decode line "ascii")))
  (setv content-length None)
  (for [line headers]
    (setv [key value] (.split line ":" 1))
    (when (= (.lower (.strip key)) "content-length")
      (setv content-length (int (.strip value)))))
  (when (is content-length None)
    (raise (ValueError "missing Content-Length header")))
  (setv body (.read stream content-length))
  (when (!= (len body) content-length)
    (raise (ValueError "incomplete LSP frame body")))
  (json.loads (.decode body "utf-8")))

(defn write-message [stream message]
  "Write one Content-Length-framed JSON-RPC message to a binary stream."
  (.write stream (encode-message message))
  (.flush stream))
