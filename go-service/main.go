package main

import (
	"crypto/rand"
	"encoding/json"
	"fmt"
	"math/big"
	"net/http"
)

type Request struct {
	Length int `json:"length"`
	Uppercase bool `json:"uppercase"`
	Lowercase bool `json:"lowercase"`
	Numbers bool `json:"numbers"`
	Symbols bool `json:"symbols"`
}
func randomChar(alphabet string) (byte, error) {
	n, err := rand.Int(rand.Reader, big.NewInt(int64(len(alphabet))))
	if err != nil { return 0, err }
	return alphabet[n.Int64()], nil
}
func handler(w http.ResponseWriter, r *http.Request) {
	w.Header().Set("Content-Type", "application/json")
	if r.Method != http.MethodPost { http.Error(w, `{"error":"POST required"}`, http.StatusMethodNotAllowed); return }
	var req Request
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil { http.Error(w, `{"error":"Invalid JSON"}`, 400); return }
	if req.Length < 8 || req.Length > 64 { http.Error(w, `{"error":"Length must be 8-64"}`, 400); return }
	groups := []string{}
	if req.Uppercase { groups = append(groups, "ABCDEFGHIJKLMNOPQRSTUVWXYZ") }
	if req.Lowercase { groups = append(groups, "abcdefghijklmnopqrstuvwxyz") }
	if req.Numbers { groups = append(groups, "0123456789") }
	if req.Symbols { groups = append(groups, "!@#$%^&*()-_=+[]{}?") }
	if len(groups)==0 || req.Length<len(groups) { http.Error(w, `{"error":"Choose valid character groups"}`, 400); return }
	alphabet := ""
	out := make([]byte, 0, req.Length)
	for _, g := range groups { c,e:=randomChar(g); if e!=nil { http.Error(w, `{"error":"Random source unavailable"}`, 500); return }; out=append(out,c); alphabet+=g }
	for len(out)<req.Length { c,e:=randomChar(alphabet); if e!=nil { http.Error(w, `{"error":"Random source unavailable"}`, 500); return }; out=append(out,c) }
	// Fisher-Yates shuffle using cryptographically secure random indices.
	for i:=len(out)-1;i>0;i-- { n,e:=rand.Int(rand.Reader,big.NewInt(int64(i+1))); if e!=nil { http.Error(w, `{"error":"Random source unavailable"}`, 500); return }; j:=int(n.Int64()); out[i],out[j]=out[j],out[i] }
	json.NewEncoder(w).Encode(map[string]string{"password":string(out)})
}
func main() {
	http.HandleFunc("/health", func(w http.ResponseWriter,r *http.Request){fmt.Fprintln(w, `{"status":"ok"}`)})
	http.HandleFunc("/generate", handler)
	fmt.Println("Go password service listening on :8081")
	http.ListenAndServe(":8081", nil)
}
