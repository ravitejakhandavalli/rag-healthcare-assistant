package com.example.healthcarerag.config;

import com.example.healthcarerag.domain.model.AppUser;
import com.example.healthcarerag.domain.model.Role;
import com.example.healthcarerag.domain.repository.AppUserRepository;
import java.time.Instant;
import java.util.UUID;
import org.springframework.boot.ApplicationRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.crypto.password.PasswordEncoder;

@Configuration
public class DataInitializer {

    @Bean
    ApplicationRunner seedUsers(AppUserRepository users, PasswordEncoder passwordEncoder) {
        return args -> {
            createUserIfMissing(users, passwordEncoder, "admin@example.com", "admin123", "Admin User", Role.ADMIN);
            createUserIfMissing(users, passwordEncoder, "clinician@example.com", "clinician123", "Clinician User", Role.CLINICIAN);
        };
    }

    private void createUserIfMissing(
            AppUserRepository users,
            PasswordEncoder passwordEncoder,
            String email,
            String password,
            String fullName,
            Role role
    ) {
        users.findByEmail(email).orElseGet(() -> users.save(new AppUser(
                UUID.randomUUID(),
                email,
                passwordEncoder.encode(password),
                fullName,
                role,
                true,
                Instant.now()
        )));
    }
}
