import { motion } from "framer-motion";

export default function AuroraBackground() {

    return (

        <>
            <motion.div
                className="aurora aurora1"
                animate={{
                    x: [0, 120, -80, 0],
                    y: [0, -60, 80, 0],
                    scale: [1, 1.15, 0.95, 1]
                }}
                transition={{
                    duration: 20,
                    repeat: Infinity,
                    ease: "easeInOut"
                }}
            />

            <motion.div
                className="aurora aurora2"
                animate={{
                    x: [0, -120, 80, 0],
                    y: [0, 80, -80, 0],
                    scale: [1, 1.2, 1, 1]
                }}
                transition={{
                    duration: 24,
                    repeat: Infinity,
                    ease: "easeInOut"
                }}
            />

            <motion.div
                className="aurora aurora3"
                animate={{
                    x: [0, 60, -40, 0],
                    y: [0, 120, -50, 0]
                }}
                transition={{
                    duration: 28,
                    repeat: Infinity,
                    ease: "easeInOut"
                }}
            />
        </>
    );

}