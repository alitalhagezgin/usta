package com.example.library.dto;

import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;

public record BookRequest(
        @NotBlank String title,
        @NotBlank String author,
        @Pattern(regexp = "\\d{13}", message = "ISBN must be 13 digits") String isbn,
        @Min(1) int copies) {
}
