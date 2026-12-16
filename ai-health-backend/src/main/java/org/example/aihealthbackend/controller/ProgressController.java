
package org.example.aihealthbackend.controller;

import jakarta.servlet.http.HttpSession;
import org.example.aihealthbackend.entity.Progress;
import org.example.aihealthbackend.service.ProgressService;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;

@RestController
@RequestMapping("/api/progress")
public class ProgressController {

    private final ProgressService progressService;

    public ProgressController(ProgressService progressService) {
        this.progressService = progressService;
    }

    // Check whether a user is logged in
    private Long getLoggedInUserId(HttpSession session) {
        Long userId = (Long) session.getAttribute("USER_ID");

        if (userId == null) {
            throw new ResponseStatusException(
                    HttpStatus.UNAUTHORIZED,
                    "Please log in first"
            );
        }

        return userId;
    }

    // Save progress for the logged-in user
    @PostMapping
    public Progress saveProgress(
            @RequestBody Progress progress,
            HttpSession session) {

        Long userId = getLoggedInUserId(session);

        return progressService.saveProgress(progress, userId);
    }

    // Get only the logged-in user's progress
    @GetMapping
    public List<Progress> getAllProgress(HttpSession session) {

        Long userId = getLoggedInUserId(session);

        return progressService.getAllProgress(userId);
    }

    // Get a specific record belonging to the logged-in user
    @GetMapping("/{id}")
    public Progress getProgressById(
            @PathVariable Long id,
            HttpSession session) {

        Long userId = getLoggedInUserId(session);

        return progressService.getProgressById(id, userId);
    }

    // Delete a record belonging to the logged-in user
    @DeleteMapping("/{id}")
    public ResponseEntity<?> deleteProgress(
            @PathVariable Long id,
            HttpSession session) {

        Long userId = getLoggedInUserId(session);

        progressService.deleteProgress(id, userId);

        return ResponseEntity.ok().body(
                java.util.Map.of(
                        "message",
                        "Progress deleted successfully"
                )
        );
    }
}