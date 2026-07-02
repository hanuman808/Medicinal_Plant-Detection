import { useState } from "react";
import { motion } from "framer-motion";
import { Send, Mail, MapPin, Phone } from "lucide-react";
import axios from "axios";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";

export default function Contact() {
  const [sending, setSending] = useState(false);

  const [form, setForm] = useState({
    name: "",
    email: "",
    subject: "",
    message: "",
  });

  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>
  ) => {
    setForm({
      ...form,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async (
    e: React.FormEvent<HTMLFormElement>
  ) => {
    e.preventDefault();

    try {
      setSending(true);

      const res = await axios.post(
        "http://localhost:8000/api/contact",
        form
      );

      toast.success(res.data.message);

      setForm({
        name: "",
        email: "",
        subject: "",
        message: "",
      });
    } catch (err: any) {
toast.error(
  err.response?.data?.detail ||
  err.response?.data?.message ||
  "Unable to send message."
);
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="min-h-screen pt-28 pb-20">
      <div className="container mx-auto px-6 max-w-3xl">

        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
        >

          <h1 className="text-4xl font-bold mb-3">
            Contact HerbAI
          </h1>

          <p className="text-muted-foreground mb-10">
            Need help identifying medicinal plants? Have questions,
            suggestions, or technical issues? Our team is happy to
            assist you.
          </p>

          <div className="grid md:grid-cols-3 gap-5 mb-10">

            <div className="rounded-xl border p-5 bg-card">
              <Mail className="text-primary mb-3" />
              <h3 className="font-semibold">Email</h3>
              <p className="text-sm text-muted-foreground">
                support@herbai.com
              </p>
            </div>

            <div className="rounded-xl border p-5 bg-card">
              <Phone className="text-primary mb-3" />
              <h3 className="font-semibold">Phone</h3>
              <p className="text-sm text-muted-foreground">
                +91 9876543210
              </p>
            </div>

            <div className="rounded-xl border p-5 bg-card">
              <MapPin className="text-primary mb-3" />
              <h3 className="font-semibold">Location</h3>
              <p className="text-sm text-muted-foreground">
                Pune, Maharashtra, India
              </p>
            </div>

          </div>

          <form
            onSubmit={handleSubmit}
            className="space-y-5"
          >
            <div className="grid md:grid-cols-2 gap-5">

              <Input
                name="name"
                placeholder="Full Name"
                value={form.name}
                onChange={handleChange}
                required
              />

              <Input
                name="email"
                type="email"
                placeholder="Email Address"
                value={form.email}
                onChange={handleChange}
                required
              />

            </div>

            <Input
              name="subject"
              placeholder="Subject"
              value={form.subject}
              onChange={handleChange}
              required
            />

            <Textarea
              rows={6}
              name="message"
              placeholder="Write your message..."
              value={form.message}
              onChange={handleChange}
              required
            />

            <Button
              type="submit"
              disabled={sending}
              className="w-full gradient-accent-bg"
            >
              <Send className="mr-2 h-4 w-4" />

              {sending
                ? "Sending..."
                : "Send Message"}
            </Button>

          </form>

        </motion.div>
      </div>
    </div>
  );
}