
package org.example.aihealthbackend.controller;

import jakarta.servlet.http.HttpSession;
import jakarta.validation.Valid;

import org.example.aihealthbackend.dto.LoginRequest;
import org.example.aihealthbackend.dto.RegisterRequest;
import org.example.aihealthbackend.entity.User;
import org.example.aihealthbackend.repository.UserRepository;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/auth")
public class AuthController {

    private final UserRepository userRepository;
    private final PasswordEncoder passwordEncoder;

    public AuthController(
            UserRepository userRepository,
            PasswordEncoder passwordEncoder) {

        this.userRepository = userRepository;
        this.passwordEncoder = passwordEncoder;
    }

    // =========================
    // REGISTER
    // =========================

    @PostMapping("/register")
    public ResponseEntity<?> register(
            @Valid @RequestBody RegisterRequest request) {

        String email = request.getEmail()
                .trim()
                .toLowerCase();

        if (userRepository.existsByEmail(email)) {
            return ResponseEntity
                    .status(HttpStatus.CONFLICT)
                    .body(Map.of(
                            "message",
                            "An account with this email already exists."
                    ));
        }

        User user = new User();
        user.setName(request.getName().trim());
        user.setEmail(email);

        // Store a BCrypt hash, never the plain-text password.
        user.setPasswordHash(
                passwordEncoder.encode(request.getPassword())
        );

        userRepository.save(user);

        return ResponseEntity
                .status(HttpStatus.CREATED)
                .body(Map.of(
                        "message",
                        "Registration successful!"
                ));
    }

    // =========================
    // LOGIN
    // =========================

    @PostMapping("/login")
    public ResponseEntity<?> login(
            @Valid @RequestBody LoginRequest request,
            HttpSession session) {

        String email = request.getEmail()
                .trim()
                .toLowerCase();

        User user = userRepository.findByEmail(email)
                .orElse(null);

        if (user == null || !passwordEncoder.matches(
                request.getPassword(),
                user.getPasswordHash())) {

            return ResponseEntity
                    .status(HttpStatus.UNAUTHORIZED)
                    .body(Map.of(
                            "message",
                            "Invalid email or password."
                    ));
        }

        // Save the logged-in user's identity in the server session.
        session.setAttribute("USER_ID", user.getId());
        session.setAttribute("USER_NAME", user.getName());
        session.setAttribute("USER_EMAIL", user.getEmail());

        return ResponseEntity.ok(
                Map.of(
                        "message", "Login successful!",
                        "name", user.getName(),
                        "email", user.getEmail()
                )
        );
    }

    // =========================
    // LOGOUT
    // =========================

    @PostMapping("/logout")
    public ResponseEntity<?> logout(HttpSession session) {

        session.invalidate();

        return ResponseEntity.ok(
                Map.of(
                        "message", "Logout successful!"
                )
        );
    }

    // =========================
    // CHECK LOGIN STATUS
    // =========================

    @GetMapping("/me")
    public ResponseEntity<?> getCurrentUser(
            HttpSession session) {

        Long userId = (Long) session.getAttribute("USER_ID");

        if (userId == null) {
            return ResponseEntity
                    .status(HttpStatus.UNAUTHORIZED)
                    .body(Map.of(
                            "message", "Please log in first."
                    ));
        }

        return ResponseEntity.ok(
                Map.of(
                        "id", userId,
                        "name", session.getAttribute("USER_NAME"),
                        "email", session.getAttribute("USER_EMAIL")
                )
        );
    }
}