
package org.example.aihealthbackend.service;

import org.example.aihealthbackend.entity.Progress;
import org.example.aihealthbackend.entity.User;
import org.example.aihealthbackend.repository.ProgressRepository;
import org.example.aihealthbackend.repository.UserRepository;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;

@Service
public class ProgressService {

    private final ProgressRepository progressRepository;
    private final UserRepository userRepository;

    public ProgressService(
            ProgressRepository progressRepository,
            UserRepository userRepository) {
        this.progressRepository = progressRepository;
        this.userRepository = userRepository;
    }

    // Save progress for the logged-in user
    public Progress saveProgress(Progress progress, Long userId) {

        User user = userRepository.findById(userId)
                .orElseThrow(() -> new ResponseStatusException(
                        HttpStatus.UNAUTHORIZED,
                        "User account not found"
                ));

        // Never trust the user ID supplied by the frontend
        progress.setUser(user);

        return progressRepository.save(progress);
    }

    // Get only the logged-in user's progress
    public List<Progress> getAllProgress(Long userId) {
        return progressRepository
                .findAllByUserIdOrderByDateDesc(userId);
    }

    // Find a record only if it belongs to the logged-in user
    public Progress getProgressById(Long id, Long userId) {
        return progressRepository
                .findByIdAndUserId(id, userId)
                .orElseThrow(() -> new ResponseStatusException(
                        HttpStatus.NOT_FOUND,
                        "Progress record not found"
                ));
    }

    // Delete only the logged-in user's record
    public void deleteProgress(Long id, Long userId) {

        Progress progress = progressRepository
                .findByIdAndUserId(id, userId)
                .orElseThrow(() -> new ResponseStatusException(
                        HttpStatus.NOT_FOUND,
                        "Progress record not found"
                ));

        progressRepository.delete(progress);
    }
}