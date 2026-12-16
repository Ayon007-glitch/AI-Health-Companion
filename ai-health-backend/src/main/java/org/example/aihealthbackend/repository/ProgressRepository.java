
package org.example.aihealthbackend.repository;

import org.example.aihealthbackend.entity.Progress;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface ProgressRepository
        extends JpaRepository<Progress, Long> {

    List<Progress> findAllByUserIdOrderByDateDesc(Long userId);

    Optional<Progress> findByIdAndUserId(Long id, Long userId);
}