
"use strict";

// MIDNIGHT WORK — MAIN WEBSITE JAVASCRIPT

const categoryList = document.getElementById("category-list");
const serviceList = document.getElementById("service-list");

// Correct ID: matches your existing HTML
const serviceSelect = document.getElementById("service_id");

const inquiryForm = document.getElementById("inquiry-form");
const formMessage = document.getElementById("form-message");

let allServices = [];

const WHATSAPP_NUMBER = "919119767200";


// STATUS MESSAGES

function showMessage(message, isError = false) {
    if (!formMessage) return;

    formMessage.textContent = message;
    formMessage.classList.toggle("error-message", isError);
}


// LOAD CATEGORIES

async function loadCategories() {
    if (!categoryList) return;

    try {
        const response = await fetch("/api/categories");

        if (!response.ok) {
            throw new Error("Unable to load service categories.");
        }

        const categories = await response.json();

        categoryList.replaceChildren();

        categories.forEach(category => {
            const card = document.createElement("article");
            card.className = "category-card";

            const heading = document.createElement("h3");
            heading.textContent = category.name;

            const description = document.createElement("p");
            description.textContent =
                category.description || "Explore our services.";

            const button = document.createElement("button");
            button.type = "button";
            button.textContent = "Explore services ↗";

            button.addEventListener("click", () => {
                showCategoryServices(category.name);
            });

            card.append(heading, description, button);
            categoryList.appendChild(card);
        });

    } catch (error) {
        categoryList.textContent = error.message;
    }
}


// LOAD SERVICES

async function loadServices() {
    if (!serviceList) return;

    try {
        const response = await fetch("/api/services");

        if (!response.ok) {
            throw new Error("Unable to load services.");
        }

        allServices = await response.json();

        displayServices(allServices);

        if (serviceSelect) {
            serviceSelect.replaceChildren();

            const defaultOption = document.createElement("option");
            defaultOption.value = "";
            defaultOption.textContent = "Choose a service (optional)";

            serviceSelect.appendChild(defaultOption);

            allServices.forEach(service => {
                const option = document.createElement("option");
                option.value = service.id;
                option.textContent = service.name;

                serviceSelect.appendChild(option);
            });
        }

    } catch (error) {
        serviceList.textContent = error.message;
    }
}


// DISPLAY SERVICES

function displayServices(services) {
    if (!serviceList) return;

    serviceList.replaceChildren();

    if (!services.length) {
        serviceList.textContent = "No services found.";
        return;
    }

    services.forEach(service => {
        const card = document.createElement("article");
        card.className = "service-card";

        const heading = document.createElement("h3");
        heading.textContent = service.name;

        const category = document.createElement("p");
        category.className = "service-category";
        category.textContent = service.category || "";

        const description = document.createElement("p");
        description.className = "service-description";
        description.textContent =
            service.description || "Details available on request.";

        const price = document.createElement("span");
        price.className = "price";

        if (
            service.starting_price !== null &&
            service.starting_price !== undefined
        ) {
            const currencySymbol =
                service.currency === "INR"
                    ? "₹"
                    : `${service.currency || ""} `;

            price.textContent =
                `Starting at ${currencySymbol}${Number(
                    service.starting_price
                ).toLocaleString("en-IN")}`;
        } else {
            price.textContent = "Custom quotation";
        }

        // No separate details link.
        // Description appears on hover through CSS.

        card.append(heading, category, description, price);
        serviceList.appendChild(card);
    });
}


// FILTER SERVICES BY CATEGORY

function showCategoryServices(categoryName) {
    const filteredServices = allServices.filter(
        service => service.category === categoryName
    );

    displayServices(filteredServices);

    if (serviceList) {
        serviceList.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    }
}


// WHATSAPP MESSAGE

function createWhatsAppMessage(data, reference, serviceName) {
    return `
MIDNIGHT WORK
NEW SERVICE INQUIRY

Inquiry Reference: ${reference}

CLIENT DETAILS
Name: ${data.name}
Email: ${data.email || "Not provided"}
Contact: ${data.contact_value || "Not provided"}

REQUESTED SERVICE
${serviceName}

PROJECT DESCRIPTION
${data.project_description}

I submitted this inquiry through the Midnight Work website.

Please review my request and contact me.

Thank you.
    `.trim();
}


// SUBMIT INQUIRY

if (inquiryForm) {
    inquiryForm.addEventListener("submit", async event => {
        event.preventDefault();

        const submitButton = inquiryForm.querySelector(
            "button[type='submit']"
        );

        if (!submitButton) return;

        const originalButtonText = submitButton.textContent;

        submitButton.disabled = true;
        submitButton.textContent = "Submitting...";

        showMessage("");

        const formData = new FormData(inquiryForm);

        const inquiryData = {
            name: String(formData.get("name") || "").trim(),
            email: String(formData.get("email") || "").trim(),

            contact_value: String(
                formData.get("contact") || ""
            ).trim(),

            service_id: formData.get("service_id") || null,

            project_description: String(
                formData.get("description") || ""
            ).trim(),

            website: String(
                formData.get("website") || ""
            ).trim()
        };

        try {
            const response = await fetch("/api/inquiries", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(inquiryData)
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.error || "Unable to submit your inquiry."
                );
            }

            if (!result.reference_code) {
                throw new Error(
                    "Inquiry was saved, but its reference number was not returned."
                );
            }

            const selectedService = allServices.find(
                service =>
                    String(service.id) ===
                    String(inquiryData.service_id)
            );

            const serviceName = selectedService
                ? selectedService.name
                : "Not specified";

            const whatsappMessage = createWhatsAppMessage(
                inquiryData,
                result.reference_code,
                serviceName
            );

            const whatsappURL =
                `https://wa.me/${WHATSAPP_NUMBER}?text=` +
                encodeURIComponent(whatsappMessage);

            inquiryForm.reset();

            showMessage(
                `Inquiry saved. Reference: ${result.reference_code}. Opening WhatsApp...`
            );

            window.location.assign(whatsappURL);

        } catch (error) {
            showMessage(error.message, true);

            submitButton.disabled = false;
            submitButton.textContent = originalButtonText;
        }
    });
}


// START WEBSITE

loadCategories();
loadServices();


// BLUR BACKGROUND ONLY WHILE ACTIVELY SCROLLING

(() => {
    let scrollTimer;

    window.addEventListener("scroll", () => {
        document.body.classList.add("is-scrolling");

        window.clearTimeout(scrollTimer);

        scrollTimer = window.setTimeout(() => {
            document.body.classList.remove("is-scrolling");
        }, 250);

    }, { passive: true });
})();
