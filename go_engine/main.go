package main

import (
	"fmt"
	"net/http"
	"time"

	"github.com/gorilla/websocket"
)

var upgrader = websocket.Upgrader{}

func streamPrices(conn *websocket.Conn) {
	for {
		// Simulated price stream – replace with real Alpaca/Crypto feed
		price := fmt.Sprintf("AAPL:%.2f", 150.0+float64(time.Now().UnixMilli()%1000)/100.0)
		_ = conn.WriteMessage(websocket.TextMessage, []byte(price))
		time.Sleep(1 * time.Second)
	}
}

func main() {
	http.HandleFunc("/ws", func(w http.ResponseWriter, r *http.Request) {
		conn, _ := upgrader.Upgrade(w, r, nil)
		go streamPrices(conn)
	})
	http.ListenAndServe(":9090", nil)
}
