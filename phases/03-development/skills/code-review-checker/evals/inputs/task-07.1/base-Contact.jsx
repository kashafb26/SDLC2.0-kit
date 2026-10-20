'use client'
import React, { useState } from 'react'
import { motion } from 'motion/react'

const CONTACT_ENDPOINT = '/api/contact'

export const Contact = () => {
  const [status, setStatus] = useState('idle') // idle | sending | success | error
  const [submissionId, setSubmissionId] = useState(() => crypto.randomUUID())

  const onSubmit = async (event) => {
    event.preventDefault()
    const form = event.target
    const payload = {
      submissionId,
      name: form.name.value,
      email: form.email.value,
      message: form.message.value,
    }
    setStatus('sending')
    try {
      const response = await fetch(CONTACT_ENDPOINT, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })
      if (!response.ok) throw new Error(`status ${response.status}`)
      setStatus('success')
      form.reset()
      setSubmissionId(crypto.randomUUID())
    } catch (error) {
      console.error('contact submit failed', error.message)
      setStatus('error')
    }
  }

  return (
    <motion.div id='contact' className='w-full px-[12%] py-10 scroll-mt-20'>
      <h2 className='text-center text-5xl font-Ovo'>Get in touch</h2>
      <form onSubmit={onSubmit} className='max-w-2xl mx-auto'>
        <label htmlFor='name' className='sr-only'>Name</label>
        <input id='name' name='name' type='text' placeholder='Enter your name' required />
        <label htmlFor='email' className='sr-only'>Email</label>
        <input id='email' name='email' type='email' placeholder='Enter your email' required />
        <label htmlFor='message' className='sr-only'>Message</label>
        <textarea id='message' name='message' rows='6' placeholder='Enter your message' required />
        <button type='submit' className='py-3 px-8 rounded-full bg-black/80 text-white'>
          Submit now
        </button>
        <p role='status' className='mt-4'>
          {status === 'success' && 'Thanks — your message has been sent.'}
          {status === 'error' && 'Something went wrong. Please try again or email me.'}
        </p>
      </form>
    </motion.div>
  )
}
