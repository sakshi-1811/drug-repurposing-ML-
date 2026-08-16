import * as React from "react";
import { cn } from "@/lib/utils";

export function Card({ className, ...props }: React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      className={cn(
        "rounded-2xl border border-border bg-white p-6 shadow-card transition-shadow duration-150 hover:shadow-card-hover",
        className
      )}
      {...props}
    />
  );
}

export function CardStatic({ className, ...props }: React.HTMLAttributes<HTMLDivElement>) {
  // Same visual language, no hover-lift — for cards inside grids that shouldn't jitter.
  return (
    <div
      className={cn("rounded-2xl border border-border bg-white p-6 shadow-card", className)}
      {...props}
    />
  );
}
