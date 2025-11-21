# Email Setup Instructions

## Gmail Configuration

To enable email notifications for orders, you need to set up Gmail App Password:

### 1. Enable 2-Factor Authentication
- Go to your Google Account settings
- Enable 2-Factor Authentication if not already enabled

### 2. Generate App Password
- Go to Google Account → Security → App passwords
- Select "Mail" and "Other (Custom name)"
- Name it "IC's Shop Django"
- Copy the generated 16-character password

### 3. Set Environment Variable
Create a `.env` file in your project root with:
```
EMAIL_HOST_PASSWORD=your-16-character-app-password
```

### 4. Test Email
- Run the development server
- Place a test order
- Check if emails are sent successfully

## Email Features

### Customer Email
- Order confirmation with details
- Payment instructions (Mobile Money: 0249440918)
- Order tracking information
- Contact details

### Admin Email
- Notification of new orders
- Order summary
- Link to admin panel

## Troubleshooting

If emails are not sending:
1. Check your Gmail app password is correct
2. Ensure 2-Factor Authentication is enabled
3. Check spam folder
4. Verify EMAIL_HOST_PASSWORD is set in .env file

## Development vs Production

For development, you can use console backend:
```python
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

For production, use SMTP backend (already configured). 