package main

import (
	"fmt"
	"math/rand"
	"time"

	"github.com/go-vgo/robotgo"
)

func main() {
	fmt.Println("Starting Glassdoor Show More Jobs clicker...")

	// Give time to focus the browser
	time.Sleep(3 * time.Second)

	clickCount := 0
	rand.Seed(time.Now().UnixNano())

	// TODO: update these coordinates to your "Show more jobs" button
	buttonX := 960
	buttonY := 900

	for {
		clickCount++
		fmt.Printf("Click #%d on 'Show more jobs'\n", clickCount)

		// Move to button and click
		robotgo.MoveMouseSmooth(buttonX, buttonY)
		time.Sleep(time.Duration(200+rand.Intn(300)) * time.Millisecond)
		robotgo.Click("left", false)

		// Wait for jobs to load
		time.Sleep(time.Duration(1800+rand.Intn(500)) * time.Millisecond)

		// Optional: small mouse move to simulate scrolling
		robotgo.MoveMouseSmooth(buttonX, buttonY-50)
		time.Sleep(200 * time.Millisecond)

		// Wait up to 10 seconds to see if button is still visible
		buttonVisible := false
		for i := 0; i < 10; i++ {
			robotgo.MoveMouseSmooth(buttonX, buttonY)
			time.Sleep(1 * time.Second)
			// Assume button is visible; in OCR version we would check text
			buttonVisible = true
			break
		}
		if !buttonVisible {
			fmt.Println("No more 'Show more jobs' button detected. Done.")
			break
		}
	}

	fmt.Printf("Finished. Total clicks: %d\n", clickCount)
}
